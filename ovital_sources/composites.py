"""Self-healing composite overlay pack builder (e.g. Google Satellite + Road Overlay).

Each logical layer slot defines an ordered list of fallback mirror endpoints and fixed
OvitalMap custom MapIDs (plus `overlay_id_1` / `overlay_id_2` bindings). During every
scheduled build, each slot probes mirrors in priority order and automatically fails over
to the first live verified endpoint so the exported `.ovmap` and JSON feed stay alive.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable

from .models import FMT_JPG, FMT_PNG, MapSource, ProbeResult, parse_serverpart_range
from .ovmap_codec import write_ovmap_file
from .prober import probe_source
from .qr_codec import encode_ovobj_qr, write_ovobj_qr_png


def _build_candidate_source(slot: dict[str, Any], mirror: dict[str, Any]) -> MapSource:
    sp_s, sp_e = parse_serverpart_range(mirror.get("serverpart"))
    use_https = bool(mirror.get("use_https", True))
    port = int(mirror.get("port", 443 if use_https else 80))
    fmt_str = str(slot.get("format", "png")).lower()
    return MapSource(
        name=str(slot["name"]),
        host=str(mirror["host"]),
        url_path=str(mirror["url_path"]),
        group=str(slot.get("group", "谷歌路网叠加")),
        category=str(slot.get("category", "satellite-imagery")),
        map_id=int(slot["map_id"]),
        min_zoom=int(slot.get("min_zoom", 1)),
        max_zoom=int(slot.get("max_zoom", 20)),
        projection=int(slot.get("projection", 0)),
        image_format=FMT_JPG if fmt_str in ("jpg", "jpeg") else FMT_PNG,
        port=port,
        use_https=use_https,
        serverpart_start=sp_s,
        serverpart_end=sp_e,
        tile_size=int(slot.get("tile_size", 256)),
        overlay_id_1=int(slot.get("overlay_id_1", 0)),
        overlay_id_2=int(slot.get("overlay_id_2", 0)),
        is_satellite=bool(slot.get("is_satellite", False)),
        is_overlay=bool(slot.get("is_overlay", False)),
        origin=f"composite:{mirror.get('label', 'primary')}",
        region=str(slot.get("region", "global")),
        network_route=str(slot.get("network_route", "overseas")),
        curated_rank=1,
        notes=str(slot.get("notes", "")),
    )


def resolve_composite_pack(
    spec_path: Path,
    probe_fn: Callable[[MapSource, float], ProbeResult] | None = None,
    timeout: float = 10.0,
    skip_probe: bool = False,
) -> tuple[dict[str, Any], list[MapSource], list[dict[str, Any]]]:
    """Resolve every slot in a composite spec by probing mirrors in failover priority order.

    Returns (spec_meta, resolved_sources, slot_audit_entries).
    """
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    prober = probe_fn or (lambda src, t: probe_source(src, timeout=t))
    resolved: list[MapSource] = []
    audits: list[dict[str, Any]] = []

    for slot in spec.get("slots", []):
        mirrors = list(slot.get("mirrors", []))
        if not mirrors:
            continue

        chosen: MapSource | None = None
        chosen_label = ""
        attempts: list[dict[str, Any]] = []

        for idx, mirror in enumerate(mirrors):
            cand = _build_candidate_source(slot, mirror)
            label = str(mirror.get("label", f"mirror-{idx}"))
            if skip_probe:
                cand.alive = True
                cand.verified_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                chosen = cand
                chosen_label = label
                attempts.append({"label": label, "alive": True, "skipped": True})
                break

            res = prober(cand, timeout)
            attempts.append(
                {
                    "label": label,
                    "alive": res.alive,
                    "latency_ms": res.latency_ms,
                    "http_status": res.http_status,
                    "error": res.error,
                }
            )
            if res.alive:
                cand.alive = True
                cand.latency_ms = res.latency_ms
                cand.http_status = res.http_status
                cand.detected_mime = res.detected_mime
                cand.tile_bytes = res.tile_bytes
                cand.tested_url = res.tested_url
                cand.verified_at = res.verified_at
                chosen = cand
                chosen_label = label
                break

        if chosen is None:
            # Keep primary mirror marked dead so audit clearly exposes outage without crashing build
            fallback_cand = _build_candidate_source(slot, mirrors[0])
            fallback_cand.alive = False
            fallback_cand.probe_error = attempts[-1]["error"] if attempts else "all_mirrors_failed"
            fallback_cand.verified_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            audits.append(
                {
                    "map_id": fallback_cand.map_id,
                    "name": fallback_cand.name,
                    "alive": False,
                    "active_mirror": None,
                    "overlay_id": fallback_cand.overlay_id_2,
                    "attempts": attempts,
                }
            )
            continue

        resolved.append(chosen)
        audits.append(
            {
                "map_id": chosen.map_id,
                "name": chosen.name,
                "alive": True,
                "active_mirror": chosen_label,
                "used_fallback": chosen_label != str(mirrors[0].get("label", "mirror-0")),
                "latency_ms": chosen.latency_ms,
                "overlay_id": chosen.overlay_id_2,
                "ovital_url": chosen.full_ovital_url,
                "serverpart": chosen.serverpart_spec,
                "attempts": attempts,
            }
        )

    return spec, resolved, audits


def build_and_write_composite_pack(
    root_dir: Path,
    spec_path: Path,
    repo_slug: str,
    branch: str = "main",
    timeout: float = 10.0,
    skip_probe: bool = False,
    probe_fn: Callable[[MapSource, float], ProbeResult] | None = None,
) -> dict[str, Any]:
    """Resolve failover mirrors and write native .ovmap + dedicated JSON subscription feed."""
    spec, resolved, audits = resolve_composite_pack(
        spec_path=spec_path,
        probe_fn=probe_fn,
        timeout=timeout,
        skip_probe=skip_probe,
    )
    pack_id = str(spec.get("pack_id", "google-road-overlay"))
    filename = str(spec.get("filename", f"{pack_id}.ovmap"))
    rel_ovmap = f"dist/ovmap/{filename}"
    ovmap_path = root_dir / rel_ovmap
    nbytes = write_ovmap_file(ovmap_path, resolved)

    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw_url = f"https://raw.githubusercontent.com/{repo_slug}/{branch}/{rel_ovmap}"
    cdn_url = f"https://cdn.jsdelivr.net/gh/{repo_slug}@{branch}/{rel_ovmap}"

    # Generate official OvitalMap `ovobj?t=37` scannable QR PNG for every resolved layer
    qr_dir = root_dir / "dist" / "qr" / pack_id
    qr_dir.mkdir(parents=True, exist_ok=True)
    qr_entries: list[dict[str, Any]] = []
    for s in resolved:
        qr_fname = f"{s.map_id}.png"
        qr_rel = f"dist/qr/{pack_id}/{qr_fname}"
        payload = write_ovobj_qr_png(root_dir / qr_rel, s, scale=8, border=4)
        qr_entries.append(
            {
                "map_id": s.map_id,
                "name": s.name,
                "overlay_id": s.overlay_id_2,
                "ovobj_qr": payload,
                "filename": qr_fname,
                "rel_path": qr_rel,
                "raw_url": f"https://raw.githubusercontent.com/{repo_slug}/{branch}/{qr_rel}",
                "cdn_url": f"https://cdn.jsdelivr.net/gh/{repo_slug}@{branch}/{qr_rel}",
            }
        )

    qr_by_id = {q["map_id"]: q for q in qr_entries}

    feed = {
        "schema_version": "1.0",
        "pack_id": pack_id,
        "title": spec.get("title", pack_id),
        "generated_at": now_iso,
        "live_count": len(resolved),
        "total_slots": len(spec.get("slots", [])),
        "ovmap": {
            "filename": filename,
            "rel_path": rel_ovmap,
            "bytes": nbytes,
            "raw_url": raw_url,
            "cdn_url": cdn_url,
        },
        "qr_codes": qr_entries,
        "slots_audit": audits,
        "sources": [
            {
                **s.to_subscription_dict(),
                "overlay_id_1": s.overlay_id_1,
                "overlay_id_2": s.overlay_id_2,
                "qr_png_cdn_url": qr_by_id[s.map_id]["cdn_url"],
                "qr_png_raw_url": qr_by_id[s.map_id]["raw_url"],
            }
            for s in resolved
        ],
    }

    feed_path = root_dir / "dist" / f"{pack_id}.json"
    feed_path.parent.mkdir(parents=True, exist_ok=True)
    feed_path.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return feed
