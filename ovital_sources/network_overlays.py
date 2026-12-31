"""Overlay choices shared by the README, comparison controls and QR dialog."""
from .readme_atlas import eligible, hist

# IDs are stable in the full subscription. QR pack IDs are intentionally separate.
GROUPS = {
    "global": (346, 361, 350, 348),
    "labels": (349, 348),
    "night": (347, 480),
    "china": (331, 344),
    "plain": (342, 343),
    "china_google": (345,),
}


def available(rows, report):
    cloud = {r["id"]: r["cloud"] for r in (report or {}).get("rows", []) if r.get("cloud")}
    flagged = {r["id"] for r in (report or {}).get("rows", []) if r.get("issues")}
    return {r["map_id"]: dict(r, domestic=cloud.get(r["map_id"])) for r in rows
            if r.get("health") and eligible(r)
            and r["map_id"] not in flagged}


def order(valid, group, preferred=None, base=None):
    """Rank compatible candidates, giving stable layers precedence over provider."""
    ids = GROUPS[group]
    china = group in ("china", "plain", "china_google")
    candidates = []
    for mid in ids:
        r = valid.get(mid)
        if not r or not r.get("is_overlay") or not r.get("is_road_overlay"):
            continue
        if r.get("projection_code") != int(china) or r.get("region") != ("china" if china else "global"):
            continue
        if china and group != "china_google" and r.get("network_route") != "china-direct":
            continue
        if base and (base.get("projection_code") != r["projection_code"]
                     or r["region"] not in ("global", base.get("region"))
                     or max(base["min_zoom"], r["min_zoom"]) > min(base["max_zoom"], r["max_zoom"])):
            continue
        info = hist(r)
        rate = info.get("rate")
        samples = info.get("samples") or 0
        latency = r["health"].get("latency_ms")
        if china and group != "china_google":
            # Overseas runner latency is not an estimate of mainland connectivity.
            cloud = r.get("domestic") or {}
            samples = cloud.get("cities") or 0
            rate = cloud.get("success", 0) / samples if samples and cloud.get("active") else None
            latency = cloud.get("median_ms") if rate is not None else None
            if rate == 0:
                continue
        measured = rate is not None and samples >= 5
        stable = 0 if measured and rate >= .95 else 2 if measured else 1
        latency = latency if latency and latency > 0 else float("inf")
        # Pinned first choice, then alternative providers. Unknown or zero latency is not fastest.
        priority = 0 if mid == preferred else 1 if mid == ids[0] else 2
        if group == "global" and mid not in (346, 361) and mid != preferred:
            priority = 3
        candidates.append((stable, priority, -(rate or 0), latency, ids.index(mid), mid))
    return [entry[-1] for entry in sorted(candidates)]


def overlay_plan(rows, report):
    valid = available(rows, report)
    plan = {group: order(valid, group) for group in GROUPS}
    plan["bing"] = order(valid, "global", 350)
    plan["tencent"] = order(valid, "china", 344)
    return plan
