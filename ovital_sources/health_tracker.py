"""Persistent long-term health ledger with anti-flap hysteresis for discovered map sources.

Prevents reliable discovered sources from vanishing on single transient CI/proxy timeouts
while immediately evicting permanently broken endpoints (401/403/404/410/non-image) and
pruning sources that fail 2 consecutive probe cycles.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from .deduplicator import canonical_key
from .models import MapSource
from .publisher import redact_url_secrets

_HARD_ERROR_PREFIXES = (
    "http_401",
    "http_403",
    "http_404",
    "http_410",
    "non_image_payload",
    "requires_api_key",
    "host_unreachable:dns_or_refused",
)


def is_hard_failure(error: str) -> bool:
    """Return True if an error indicates permanent endpoint failure rather than transient jitter."""
    low = (error or "").strip().lower()
    if not low:
        return False
    return any(low.startswith(p) for p in _HARD_ERROR_PREFIXES)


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
    path.write_text(
        json.dumps(ledger, ensure_ascii=False, separators=(",", ":"), sort_keys=True),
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


def reconcile_health(
    sources: list[MapSource],
    ledger: dict[str, dict[str, Any]],
    now_iso: str | None = None,
    grace_min_streak: int = 2,
    prune_days: int = 30,
) -> tuple[list[MapSource], list[MapSource], dict[str, Any]]:
    """Update persistent health ledger and partition `sources` into (live, dead, stats).

    Anti-flap invariant:
      - Any live probe immediately resets `streak_fail = 0`, increments `streak_ok`, updates EMA latency.
      - Any hard failure (401/403/404/410/non-image/DNS refused) drops immediately.
      - A single transient failure on a proven healthy source (`streak_ok >= grace_min_streak`)
        is grace-preserved for 1 cycle (`streak_fail == 1`), then dropped on 2 consecutive failures.
    """
    now = datetime.now(timezone.utc)
    iso = now_iso or now.strftime("%Y-%m-%dT%H:%M:%SZ")
    live: list[MapSource] = []
    dead: list[MapSource] = []
    grace_preserved = 0

    for src in sources:
        key = redact_url_secrets(canonical_key(src))
        rec = dict(ledger.get(key) or {})
        ok_cnt = int(rec.get("ok", 0))
        fail_cnt = int(rec.get("fail", 0))
        streak_ok = int(rec.get("streak_ok", 0))
        streak_fail = int(rec.get("streak_fail", 0))
        avg_ms = rec.get("avg_ms")

        if src.alive:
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
        can_grace = (not hard) and (streak_ok >= grace_min_streak) and (streak_fail == 1)

        if can_grace:
            # Preserve proven-stable source across 1 transient network/CI hiccup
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
