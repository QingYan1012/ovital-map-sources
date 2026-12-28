"""Persistent long-term health ledger with anti-flap hysteresis for discovered map sources.

Prevents reliable discovered sources from vanishing on single transient CI/proxy timeouts
while immediately evicting permanently broken endpoints (401/410/non-image) and
pruning sources that fail 2 consecutive probe cycles (403/404 get one grace if previously stable).
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .deduplicator import canonical_key
from .models import MapSource
from .review_profiles import alpine_layer, clear_map
from .endpoint_review import TEMP
from .secrets import redact_url_secrets

# Permanent failures that never receive grace (auth / gone / non-image / DNS refused).
_HARD_ERROR_PREFIXES = (
    "admission_review",
    "http_401",
    "http_410",
    "non_image_payload",
    "blank_or_placeholder",
    "requires_api_key",
    "host_unreachable:dns_or_refused",
)

# Soft-hard: usually permanent, but a single miss on a stable source may be CI/CDN flap.
_GRACEABLE_HARD_PREFIXES = (
    "http_403",
    "http_404",
)


def is_hard_failure(error: str) -> bool:
    """Return True if an error indicates permanent endpoint failure rather than transient jitter."""
    low = (error or "").strip().lower()
    if not low:
        return False
    return any(low.startswith(p) for p in _HARD_ERROR_PREFIXES) or any(
        low.startswith(p) for p in _GRACEABLE_HARD_PREFIXES
    )


def is_graceable_hard_failure(error: str) -> bool:
    """403/404 can receive one grace cycle on proven-stable sources."""
    low = (error or "").strip().lower()
    return any(low.startswith(p) for p in _GRACEABLE_HARD_PREFIXES)


def load_health_ledger(path: Path | None) -> dict[str, dict[str, Any]]:
    if not path or not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {}
        return {
            redact_url_secrets(str(k)): v
            for k, v in data.items()
            if isinstance(v, dict)
        }
    except Exception:
        return {}


def save_health_ledger(path: Path, ledger: dict[str, dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    # Compact JSON keeps disk footprint minimal (~20 KB for 500 tracked sources)
    redacted = {redact_url_secrets(str(k)): v for k, v in ledger.items()}
    path.write_text(
        json.dumps(redacted, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
        encoding="utf-8",
    )


def stability_tier(entry: dict[str, Any]) -> str:
    """Classify long-term stability: gold (>=5 ok streak), silver (>=2), bronze (1), grace."""
    if entry.get("grace"):
        return "grace"
    streak = int(entry.get("streak_ok", 0))
    if streak >= 5:
        return "gold"
    if streak >= 2:
        return "silver"
    return "bronze"


_ALPINE_TRANSIENT = frozenset({
    "http_415", "http_429", "http_500", "http_502", "http_503", "http_504", "timeout",
})


def _recent_success(entry, iso):
    try:
        age = datetime.fromisoformat(iso) - datetime.fromisoformat(entry["last_ok"])
    except (KeyError, TypeError, ValueError):
        return False
    return timedelta(0) <= age < timedelta(hours=36)


def reconcile_health(
    sources: list[MapSource],
    ledger: dict[str, dict[str, Any]],
    now_iso: str | None = None,
    grace_min_streak: int = 2,
    prune_days: int = 30,
    *,
    previous: list[MapSource] | None = None,
) -> tuple[list[MapSource], list[MapSource], dict[str, Any]]:
    """Update persistent health ledger and partition `sources` into (live, dead, stats).

    Anti-flap invariant:
      - Any live probe immediately resets `streak_fail = 0`, increments `streak_ok`, updates EMA latency.
      - Hard failures 401/410/non-image/DNS refused drop immediately.
      - A single transient or graceable-hard (403/404) failure on a proven healthy source (`streak_ok >= grace_min_streak`)
        is grace-preserved for 1 cycle (`streak_fail == 1`), then dropped on 2 consecutive failures.
      - Matching Alpine outages can retain previously listed layers for at most 3 misses and <36 h.
    """
    now = datetime.now(timezone.utc)
    iso = now_iso or now.strftime("%Y-%m-%dT%H:%M:%SZ")
    live: list[MapSource] = []
    dead: list[MapSource] = []
    grace_preserved = 0
    from .admission import fingerprint

    # Count distinct previously published layers, not aliases or changed endpoints.
    prior = {fingerprint(s) for s in previous or () if alpine_layer(s) or clear_map(s)}
    shared = {}
    for s in sources:
        layer = alpine_layer(s)
        if (layer and not s.alive and s.probe_error in _ALPINE_TRANSIENT
                and fingerprint(s) in prior):
            shared.setdefault(s.probe_error, set()).add(layer)

    for src in sources:
        key = redact_url_secrets(canonical_key(src))
        rec = dict(ledger.get(key) or {})
        ok_cnt = int(rec.get("ok", 0))
        fail_cnt = int(rec.get("fail", 0))
        streak_ok = int(rec.get("streak_ok", 0))
        streak_fail = int(rec.get("streak_fail", 0))
        avg_ms = rec.get("avg_ms")

        from .reliability import record_day
        record_day(rec, iso, src.alive)
        if src.alive:
            rec.pop("last_error", None)
            ok_cnt += 1
            streak_ok += 1
            streak_fail = 0
            if src.latency_ms is not None:
                avg_ms = (
                    int(src.latency_ms)
                    if avg_ms is None
                    else int(0.6 * src.latency_ms + 0.4 * int(avg_ms))
                )
            rec.update(
                {
                    "ok": ok_cnt,
                    "fail": fail_cnt,
                    "streak_ok": streak_ok,
                    "streak_fail": 0,
                    "avg_ms": avg_ms,
                    "last_ok": iso,
                    "last_seen": iso,
                    "grace": False,
                }
            )
            ledger[key] = rec
            live.append(src)
            continue

        # Probe failed
        fail_cnt += 1
        streak_fail += 1
        hard = is_hard_failure(src.probe_error)
        graceable_hard = is_graceable_hard_failure(src.probe_error)
        can_grace = (
            streak_ok >= grace_min_streak
            and streak_fail == 1
            and ((not hard) or graceable_hard)
        )

        from . import nasa_daily
        if nasa_daily.matches(src):
            if src.probe_error in (nasa_daily.WAIT, nasa_daily.BLANK):
                can_grace = nasa_daily.may_preserve(src, rec, iso)
            elif not (src.daily_check or {}).get("previous_live"):
                can_grace = False

        if alpine_layer(src):
            # No recovery by grace. A real probe and admission are required after removal.
            published = fingerprint(src) in prior
            can_grace = published and can_grace
            if src.probe_error in _ALPINE_TRANSIENT:
                correlated = len(shared.get(src.probe_error, ())) >= 2
                can_grace = (published and streak_ok >= grace_min_streak
                             and _recent_success(rec, iso)
                             and streak_fail <= (3 if correlated else 1))

        if clear_map(src):
            # Unknown non-image responses need independent confirmation. Auth never qualifies.
            can_grace = (fingerprint(src) in prior and streak_ok >= grace_min_streak
                         and streak_fail == 1 and _recent_success(rec, iso)
                         and src.probe_error in {TEMP, "timeout", "http_429", "http_500",
                                                 "http_502", "http_503", "http_504"})
        if alpine_layer(src) and src.probe_error in {"redirect", "service_error"}:
            can_grace = False
        rec["last_error"] = src.probe_error or ""
        if can_grace:
            src.alive = True
            if src.latency_ms is None and avg_ms is not None:
                src.latency_ms = int(avg_ms)
            rec.update(
                {
                    "ok": ok_cnt,
                    "fail": fail_cnt,
                    "streak_ok": streak_ok,
                    "streak_fail": streak_fail,
                    "avg_ms": avg_ms,
                    "last_seen": iso,
                    "grace": True,
                }
            )
            ledger[key] = rec
            live.append(src)
            grace_preserved += 1
        else:
            rec.update(
                {
                    "ok": ok_cnt,
                    "fail": fail_cnt,
                    "streak_ok": 0,
                    "streak_fail": streak_fail,
                    "avg_ms": avg_ms,
                    "last_seen": iso,
                    "grace": False,
                    "last_error": src.probe_error or "",
                }
            )
            ledger[key] = rec
            dead.append(src)

    # Prune stale entries not seen within `prune_days` to bound disk usage
    cutoff = (now - timedelta(days=prune_days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    stale_keys = [k for k, v in ledger.items() if str(v.get("last_seen", "")) < cutoff]
    for k in stale_keys:
        del ledger[k]

    stats = {
        "live": len(live),
        "dead": len(dead),
        "grace_preserved": grace_preserved,
        "tracked_total": len(ledger),
        "pruned_stale": len(stale_keys),
    }
    return live, dead, stats

def should_defer_probe(entry: dict[str, Any], *, fail_threshold: int = 3,
                       now: datetime | None = None) -> bool:
    """Retry chronic failures according to their last error, independently of build frequency."""
    if entry.get("streak_ok") or int(entry.get("streak_fail", 0)) < fail_threshold:
        return False
    try:
        last = datetime.strptime(entry["last_seen"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except (KeyError, TypeError, ValueError):
        return False
    elapsed = (now or datetime.now(timezone.utc)) - last
    error = str(entry.get("last_error", "")).lower()
    hours = 48
    if any(code in error for code in ("401", "410")):
        hours = 168
    elif any(code in error for code in ("403", "404")):
        hours = 96
    elif any(code in error for code in ("timeout", "timed out", "500", "502", "503", "504")):
        hours = 24
    hours = min(168, hours * 2 ** min(3, int(entry["streak_fail"]) - fail_threshold))
    return timedelta(0) <= elapsed < timedelta(hours=hours)


def partition_probe_targets(
    sources: list[MapSource],
    ledger: dict[str, dict[str, Any]],
) -> tuple[list[MapSource], list[MapSource]]:
    """Split sources into (to_probe, deferred_dead_without_probe)."""
    to_probe: list[MapSource] = []
    deferred: list[MapSource] = []
    for src in sources:
        key = redact_url_secrets(canonical_key(src))
        entry = ledger.get(key) or {}
        from . import nasa_daily
        daily_retry = (nasa_daily.matches(src) and entry.get("last_error") in
                       (nasa_daily.WAIT, nasa_daily.BLANK, "blank_or_placeholder"))
        alpine_retry = alpine_layer(src) and entry.get("last_error") in _ALPINE_TRANSIENT
        un_retry = clear_map(src) and entry.get("last_error") in {"non_image_payload", TEMP}
        if not daily_retry and not alpine_retry and not un_retry and should_defer_probe(entry):
            src.alive = False
            src.probe_error = str(entry.get("last_error") or "deferred_chronic_failure")
            deferred.append(src)
        else:
            to_probe.append(src)
    return to_probe, deferred
