"""Per-build scheduling and measurement. Never persist tile bodies."""
import json
import threading
import time
from collections import Counter, OrderedDict, defaultdict, deque
from concurrent.futures import FIRST_COMPLETED, Future, wait
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError

from .deduplicator import canonical_key
from . import prober


def scheduled(pool, sources, submit, workers, limit):
    """Keep host backlogs outside worker threads. Start long queues early."""
    queues = defaultdict(deque)
    for source in sources:
        queues[source.host.lower()].append(source)
    ready = deque(sorted(queues, key=lambda h: len(queues[h])/limit(h), reverse=True))
    active = Counter()
    pending = {}
    while ready or pending:
        while ready and len(pending) < workers:
            host = ready.popleft()
            source = queues[host].popleft()
            pending[submit(pool, source)] = (host, source)
            active[host] += 1
            if queues[host] and active[host] < limit(host):
                ready.append(host)
        done, _ = wait(pending, return_when=FIRST_COMPLETED)
        for task in done:
            host, source = pending.pop(task)
            if active[host] == limit(host) and queues[host]:
                ready.append(host)
            active[host] -= 1
            yield source, task.result()


class Plan:
    def __init__(self, ledger, cap=4, workers=80):
        self.started = time.perf_counter()
        self.seconds = {}
        self.counts = Counter()
        self.lock = threading.Lock()
        self.capacity = threading.Condition()
        self.workers = min(80, max(1, workers))
        self.active = 0
        self.hosts, self.dead, self.errors = {}, {}, {}
        self.pending = OrderedDict()
        self.ledger = ledger
        self.cap = min(4, max(1, cap))
        self.limits = {}

    def timed(self, name, fn, *args, **kwargs):
        start = time.perf_counter()
        result = fn(*args, **kwargs)
        self.seconds[name] = round(time.perf_counter()-start, 3)
        return result

    def prepare(self, sources, workers):
        from . import nasa_daily
        slow = 0
        groups = defaultdict(list)
        for s in sources:
            rec = self.ledger.get(canonical_key(s), {})
            ms = rec.get("avg_ms") or 0
            limit = 1 if rec.get("streak_fail") or ms > 3000 else (
                4 if 0 < ms < 750 else 2 if ms > 1500 else 3)
            if nasa_daily.matches(s) and rec.get("last_error") in (nasa_daily.WAIT, nasa_daily.BLANK):
                limit = 3
            if "429" in str(rec.get("last_error", "")):
                self.limits[s.host.lower()] = 1
            slow += limit == 1
            host = s.host.lower()
            groups[host].append(limit)
        for host, values in groups.items():
            # A single slow layer should not serialize an otherwise healthy host.
            values.sort()
            self.limits[host] = min(self.limits.get(host, self.cap), values[(len(values)-1)//2])
        with self.capacity:
            self.workers = max(1, min(workers, self.workers, 48 + len(self.limits)//4 + slow//8))
            return self.workers

    def limit(self, host):
        return 1 if host == "imagico.de" else self.limits.get(host, min(self.cap, 3))

    def review(self, checker, source, timeout):
        host = source.host.lower()
        with self.lock:
            if host not in self.hosts:
                self.hosts[host] = threading.Semaphore(self.limit(host))
            sem = self.hosts[host]
        with sem:
            return checker(source, timeout)

    def probe(self, source, timeout, composite=False):
        # Share host capacity, but keep mirror failures out of the main circuit breaker.
        host = source.host.lower()
        with self.capacity:
            self.capacity.wait_for(lambda: self.active < self.workers)
            self.active += 1
        try:
            return prober.probe_source(source, timeout, self.hosts, self.lock,
                                       self.limit(host),
                                       None if composite else self.dead,
                                       None if composite else self.errors, plan=self)
        finally:
            with self.capacity:
                self.active -= 1
                self.capacity.notify()

    def mirror(self, source, timeout):
        return self.probe(source, timeout, True)

    def read(self, source, req, timeout, context):
        headers = tuple(sorted(req.header_items()))
        if any(k.lower() in ("cookie", "authorization") for k, _ in headers):
            return prober._read_probe_tile(req, timeout, context)
        start = time.perf_counter()
        key = (req.full_url, headers, timeout)
        with self.lock:
            self.counts["tile_lookups"] += 1
            future = self.pending.get(key)
            if future is None:
                self.pending[key] = future = Future()
                owner = True
                self.counts["tile_fetches"] += 1
            else:
                owner = False
                self.counts["tile_hits"] += 1
        if not owner:
            try:
                result, cost = future.result()
            except Exception:
                with self.lock:
                    self.counts["tile_shared_errors"] += 1
                raise
            with self.lock:
                self.counts["tile_saved_ms"] += max(0, cost - round((time.perf_counter()-start)*1000))
            return result
        try:
            ms = self.ledger.get(canonical_key(source), {}).get("avg_ms") or 0
            first = min(timeout, max(3, ms / 250)) if ms else timeout
            try:
                result = prober._read_probe_tile(req, first, context)
            except (URLError, TimeoutError) as exc:
                if isinstance(exc, HTTPError):
                    if exc.code not in (502, 503, 504) or exc.headers.get("Retry-After"):
                        raise
                    exc.close()
                elif first >= timeout or not isinstance(getattr(exc, "reason", exc), TimeoutError):
                    raise
                with self.lock:
                    self.counts["retries"] += 1
                time.sleep(0.15)
                result = prober._read_probe_tile(req, timeout, context)
            future.set_result((result, round((time.perf_counter()-start)*1000)))
            with self.lock:
                if result[0] != 200 or not result[1]:
                    self.pending.pop(key, None)
                while len(self.pending) > 128:
                    done = next((k for k, v in self.pending.items() if v.done()), None)
                    if done is None:
                        break
                    del self.pending[done]
            return result
        except BaseException as exc:
            future.set_exception(exc)
            with self.lock:
                self.pending.pop(key, None)
            raise


def reuse_recent(sources, previous, ledger, path, now=None, reviews=None):
    from .admission import fingerprint
    now = now or datetime.now(timezone.utc)
    reviews = reviews or {}
    old = {fingerprint(s): s for s in previous}
    rows = json.loads(path.read_text(encoding="utf8"))["sources"] if path.exists() else []
    core = {row["map_id"] for row in rows if row.get("origin") == "curated"}
    health = {row["map_id"]: row.get("health", {}) for row in rows}
    pending, reused = [], []
    for s in sources:
        prev = old.get(fingerprint(s))
        h = health.get(prev.map_id, {}) if prev else {}
        rec = ledger.get(canonical_key(s), {})
        try:
            age = (now - datetime.fromisoformat(h["verified_at"].replace("Z", "+00:00"))).total_seconds()
        except (KeyError, ValueError, TypeError, AttributeError):
            age = -1
        if (not prev or prev.map_id in core
                or reviews.get(fingerprint(s), {}).get("status") in ("存量待复核", "待验证", "隔离", "宽限保留")
                or not 0 <= age < 21600 or not h.get("alive") or h.get("grace")
                or rec.get("streak_fail") or rec.get("streak_ok", 0) < 5
                or s.image_format != prev.image_format or s.referer or s.requires_key
                or s.is_satellite or prev.is_satellite or s.origin == "curated"
                or any(tag in s.host.lower() for tag in ("imagico", "un.org", "nasa", "noaa"))
                or any(tag in s.url_path.lower() for tag in ("time=", "date=", "latest", "current"))):
            pending.append(s)
            continue
        s.alive, s.verified_at = True, h["verified_at"]
        s.latency_ms, s.http_status = h.get("latency_ms"), h.get("http_status")
        s.detected_mime, s.tile_bytes = h.get("mime", ""), h.get("tile_bytes", 0)
        reused.append(s)
    return pending, reused


def record(path, plan, mode, intake, changes, duplicates):
    feeds = intake["feeds"]
    totals = Counter()
    for feed in feeds.values():
        totals.update({k: feed.get(k, 0) for k in ("passed", "failed", "new", "historical", "rejected")})
    n = totals["passed"] + totals["failed"]
    row = dict(time=changes["generated_at"], mode=mode,
               repos=sum(k.startswith("discover:github:") for k in feeds),
               duplicates=duplicates, added=changes["added_count"], removed=changes["removed_count"],
               rate=round(100 * totals["passed"]/n, 1) if n else None,
               seconds=plan.seconds, elapsed=round(time.perf_counter()-plan.started, 2),
               **totals, **plan.counts)
    for kind in ("file", "tile"):
        lookups = row.setdefault(kind+"_lookups", 0)
        hits = row.setdefault(kind+"_hits", 0)
        row[kind+"_hit_rate"] = round(100*hits/lookups, 2) if lookups else None
        row.setdefault(kind+"_fetches", 0)
    row["tile_fetches"] += row.get("retries", 0)
    row["productive_repos"] = sum(k.startswith("discover:github:") and v["parsed"] > 0
                                  for k, v in feeds.items())
    previous = json.loads(path.read_text(encoding="utf8")) if path.exists() else []
    history = previous[-29:] + [row]
    path.write_text(json.dumps(history, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    print("Performance:", json.dumps(row))
    return history


def panel(history):
    from html import escape
    if not history:
        return "<p>完成首次在线检测后显示统计。</p>"
    r = history[-1]
    candidates = (("new", "首次发现"), ("historical", "历史候选")) if "historical" in r else (
        ("new", "上轮订阅外候选"),)
    fields = (("repos", "扫描仓库"), *candidates, ("duplicates", "去重及排除"),
              ("rejected", "规则拒绝"), ("tested", "安排检测"), ("deferred", "延期"),
              ("reused", "复用实测"), ("file_hits", "省去文件下载"), ("tile_hits", "省去瓦片请求"),
              ("retries", "重试"), ("added", "新增（含恢复）"), ("recovered", "恢复"), ("removed", "移除"))
    cards = " · ".join(f"{label} {int(r.get(key, 0))}" for key, label in fields)
    cache_info = ""
    if "tile_lookups" in r:
        details = []
        for kind, title in (("file", "仓库文件"), ("tile", "普通测活瓦片")):
            rate = r[kind+"_hit_rate"]
            percent = "—" if rate is None else f"{float(rate):g}%"
            details.append(f"{title}命中 {int(r[kind+'_hits'])}/{int(r[kind+'_lookups'])}"
                           f"（{percent}），发起请求 {int(r[kind+'_fetches'])} 次")
        saved = (r.get("file_saved_ms", 0) + r.get("tile_saved_ms", 0)) / 1000
        cache_info = ("<p>" + " · ".join(details) + "</p>"
                      f"<p>有解析结果的仓库 {int(r.get('productive_repos', 0))} 个。"
                      f"按原请求耗时估算，累计节省 {saved:.2f} 秒，含并行请求。"
                      "仅统计进入缓存的任务，不含专项检测及上游内部重试。</p>")
    stages = dict(versions="版本", collect="采集", dedup="去重", probe="测活",
                  admission="复核", composite="组合", satellite="卫星索引", nasa="NASA")
    timing = " · ".join(f"{label} {float(r['seconds'][key]):.1f}s"
                        for key, label in stages.items() if key in r["seconds"])
    rows = []
    peak = max(1, max(float(item["elapsed"]) for item in history))
    modes = dict(full="完整", quick="快速", deep="深度")
    for item in reversed(history):
        t = float(item["elapsed"])
        rate = "—" if item["rate"] is None else f"{float(item['rate']):g}%"
        stamp = escape(item["time"][:16].replace("T", " "))
        rows.append(f'<tr><td>{stamp}</td><td>{modes.get(item["mode"], "—")}</td>'
                    f'<td>{rate}</td><td>+{int(item["added"])} / −{int(item["removed"])}</td>'
                    f'<td><meter max="{peak}" value="{t}"></meter> {t:.1f}s</td></tr>')
    return (f"<p>{cards}</p>{cache_info}<p>{timing}</p><h3>最近 {len(history)} 次检测</h3>"
            '<div style="overflow:auto"><table style="width:100%;white-space:nowrap;text-align:left">'
            '<thead><tr><th>时间（UTC）</th><th>模式</th><th>通过率</th><th>增减</th><th>耗时</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table></div>'
            '<p>通过率按本轮通过和失败的候选计算，排除复用与延期。耗时截至页面生成前，部分阶段并行。</p>')
