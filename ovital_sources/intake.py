"""Accounting for discovery runs. Only aggregate labels and counts are exported."""
from collections import Counter, defaultdict
from contextvars import ContextVar
from threading import Lock

_CURRENT = ContextVar("intake", default=None)


def reject(reason):
    scope = _CURRENT.get()
    if scope:
        audit, label = scope
        with audit.lock:
            audit.errors[label][reason] += 1


class Intake:
    def __init__(self):
        self.groups = defaultdict(list)
        self.errors = defaultdict(Counter)
        self.lock = Lock()

    def run(self, label, fn, *args, propagate=False, **kwargs):
        token = _CURRENT.set((self, label))
        try:
            result = fn(*args, **kwargs)
            self.groups[label].extend(result)
            return result
        except Exception as exc:
            if propagate:
                raise
            reject("upstream_" + type(exc).__name__)
            self.groups.setdefault(label, [])
            return []
        finally:
            _CURRENT.reset(token)

    def results(self, unique, outcomes, known=()):
        from .admission import identity
        from .deduplicator import canonical_key
        winners = {id(s) for s in unique}
        accepted = {canonical_key(s) for s in unique}
        previous = {canonical_key(s) for s in self.groups.get("previous_live_pool", [])}
        feeds = {}
        for name, batch in sorted(self.groups.items()):
            counts = Counter()
            for src in batch:
                key = canonical_key(src)
                if key not in accepted:
                    counts["excluded"] += 1
                elif id(src) not in winners:
                    counts["duplicates"] += 1
                else:
                    counts["retained"] += 1
                    if key not in previous:
                        returning = identity(src) in known or outcomes.get(id(src)) == "deferred"
                        counts["historical" if returning else "new"] += 1
                    counts[outcomes.get(id(src), "not_tested")] += 1
            reasons = self.errors[name]
            events = {k: v for k, v in reasons.items() if k.startswith(("upstream_", "qms_"))
                      or k in ("file_read_or_decode", "no_matching_files", "repository_tree_error",
                               "wayback_unavailable", "unsupported_feed", "invalid_xml", "invalid_json")}
            rejected = sum(reasons.values()) - sum(events.values())
            fields = ("retained", "duplicates", "excluded", "new", "historical", "passed", "failed", "deferred", "reused", "not_tested")
            feeds[name] = dict(parsed=len(batch), collected=len(batch)+rejected,
                               rejected=rejected, events=events,
                               reasons=dict(sorted(reasons.items())), **{k: counts[k] for k in fields})
        return dict(previous_pool=bool(previous), unique=len(unique), feeds=feeds)
