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

from .discoverer import is_safe_public_host
from .live_versions import LiveVersions, apply_live_versions_to_url

def _fallback_display_name(slot_name: str, mirror_label: str, host: str) -> str:
    """When a composite slot falls back, reflect the active provider in the published name."""
    label = (mirror_label or "").lower()
    host_l = (host or "").lower()
    if "esri" in label or "arcgisonline" in host_l:
        provider = "Esri境界地名注记"
    elif "tencent" in label or "gtimg" in host_l:
        provider = "腾讯路网注记"
    elif "amap" in label or "autonavi" in host_l:
        provider = "高德路网注记"
    else:
        provider = mirror_label or host
    # Keep the 【国内直连】 prefix when present; replace the primary-provider claim.
    prefix = ""
    rest = slot_name
    if slot_name.startswith("【") and "】" in slot_name:
        prefix, rest = slot_name.split("】", 1)
        prefix = prefix + "】"
    # Drop misleading Tianditu/Bing-specific claims when mirror changed
    return f"{prefix}{provider}（主源回退·{mirror_label}）"

from .models import FMT_JPG, FMT_PNG, PROJ_WEBMERCATOR_CHINA, PROJ_WEBMERCATOR_GLOBAL, MapSource, ProbeResult, parse_serverpart_range
from .secrets import sanitize_tianditu_key
from .ovmap_codec import write_ovmap_file
from .prober import probe_source
from .qr_codec import encode_ovobj_qr, write_ovobj_qr_png


def gallery_encoding(map_id: int) -> tuple[int | None, int]:
    """Mask and quiet zone tested at native, 224 and 448 px. Keep QR data unchanged."""
    return {800: (4, 4), 804: (4, 4), 821: (2, 5)}.get(map_id, (None, 4))


def _build_candidate_source(
    slot: dict[str, Any],
    mirror: dict[str, Any],
    live_versions: LiveVersions | None = None,
) -> MapSource:
    sp_s, sp_e = parse_serverpart_range(mirror.get("serverpart"))
    use_https = bool(mirror.get("use_https", True))
    port = int(mirror.get("port", 443 if use_https else 80))
    fmt_str = str(slot.get("format", "png")).lower()
    host = str(mirror["host"])
    url_path = str(mirror["url_path"])
    if live_versions is not None:
        url_path = apply_live_versions_to_url(host, url_path, live_versions)
    url_path, keyed = sanitize_tianditu_key(url_path)
    return MapSource(
        name=str(slot["name"]),
        host=host,
        url_path=url_path,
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
        requires_key=keyed,
        notes=str(slot.get("notes", "")),
    )


def resolve_composite_pack(
    spec_path: Path,
    probe_fn: Callable[[MapSource, float], ProbeResult] | None = None,
    timeout: float = 10.0,
    skip_probe: bool = False,
    live_versions: LiveVersions | None = None,
) -> tuple[dict[str, Any], list[MapSource], list[dict[str, Any]]]:
    """Resolve every slot in a composite spec by probing mirrors in failover priority order.

    Returns (spec_meta, resolved_sources, slot_audit_entries).
    """
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    from concurrent.futures import ThreadPoolExecutor
    from .performance import Plan
    prober = probe_fn or Plan({}).mirror
    resolved: list[MapSource] = []
    audits: list[dict[str, Any]] = []

    def resolve(slot):
        mirrors = list(slot.get("mirrors", []))
        if not mirrors:
            return None, None

        chosen: MapSource | None = None
        chosen_label = ""
        attempts: list[dict[str, Any]] = []

        for idx, mirror in enumerate(mirrors):
            cand = _build_candidate_source(slot, mirror, live_versions=live_versions)
            label = str(mirror.get("label", f"mirror-{idx}"))
            keyed_placeholder = "YOUR_TIANDITU_TK" in (cand.url_path or "") or cand.requires_key
            if keyed_placeholder:
                # Personal keys are not published; skip to the next public fallback mirror.
                attempts.append({"label": label, "alive": False, "error": "requires_api_key"})
                continue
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
            fallback_cand = _build_candidate_source(slot, mirrors[0], live_versions=live_versions)
            fallback_cand.alive = False
            fallback_cand.probe_error = attempts[-1]["error"] if attempts else "all_mirrors_failed"
            fallback_cand.verified_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            audit = (
                {
                    "map_id": fallback_cand.map_id,
                    "name": fallback_cand.name,
                    "alive": False,
                    "active_mirror": None,
                    "overlay_id": fallback_cand.overlay_id_2,
                    "attempts": attempts,
                }
            )
            return None, audit

        used_fallback = chosen_label != str(mirrors[0].get("label", "mirror-0"))
        if used_fallback:
            chosen.name = _fallback_display_name(str(slot.get("name", chosen.name)), chosen_label, chosen.host)
            # Keep notes honest about the active mirror
            chosen.notes = (chosen.notes + " | " if chosen.notes else "") + f"active_mirror={chosen_label}"
        audit = (
            {
                "map_id": chosen.map_id,
                "name": chosen.name,
                "alive": True,
                "active_mirror": chosen_label,
                "used_fallback": used_fallback,
                "latency_ms": chosen.latency_ms,
                "overlay_id": chosen.overlay_id_2,
                "ovital_url": chosen.full_ovital_url,
                "serverpart": chosen.serverpart_spec,
                "attempts": attempts,
            }
        )

        return chosen, audit

    slots = spec.get("slots", [])
    with ThreadPoolExecutor(max_workers=min(11, len(slots) or 1)) as pool:
        for source, row in pool.map(resolve, slots):
            if source:
                resolved.append(source)
            if row:
                audits.append(row)
    return spec, resolved, audits


def build_and_write_composite_pack(
    root_dir: Path,
    spec_path: Path,
    repo_slug: str,
    branch: str = "main",
    timeout: float = 10.0,
    skip_probe: bool = False,
    probe_fn: Callable[[MapSource, float], ProbeResult] | None = None,
    live_versions: LiveVersions | None = None,
    resolution=None,
) -> dict[str, Any]:
    """Resolve failover mirrors and write native .ovmap + dedicated JSON subscription feed."""
    spec, resolved, audits = resolution or resolve_composite_pack(
        spec_path=spec_path,
        probe_fn=probe_fn,
        timeout=timeout,
        skip_probe=skip_probe,
        live_versions=live_versions,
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
        mask, border = gallery_encoding(s.map_id) if pack_id == "google-road-overlay" else (None, 4)
        payload = write_ovobj_qr_png(root_dir / qr_rel, s, scale=8, border=border, mask=mask)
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


def build_proxy_google_sources(
    proxy_host: str,
    access_key: str = "",
    use_https: bool = True,
    port: int | None = None,
) -> list[MapSource]:
    """Generate 6 self-hosted Cloudflare Workers Google+Road overlay MapSource layers (IDs 830..842)."""
    clean_host = proxy_host.strip().removeprefix("https://").removeprefix("http://").rstrip("/")
    if not clean_host:
        raise ValueError("proxy_host must not be empty")
    host_only = clean_host
    resolved_port = port if port is not None else (443 if use_https else 80)
    if ":" in clean_host and not clean_host.endswith("]"):
        h_part, p_part = clean_host.rsplit(":", 1)
        if p_part.isdigit():
            host_only = h_part
            resolved_port = int(p_part)
    if not is_safe_public_host(host_only):
        raise ValueError(f"Unsafe or invalid proxy host: {host_only!r}")

    key_suffix = f"&k={access_key.strip()}" if access_key.strip() else ""

    return [
        MapSource(
            name="【自建直连】谷歌卫星+谷歌路网（无偏移 WGS84）",
            host=host_only,
            url_path=f"/vt?lyrs=s&hl=zh-CN&x={{$x}}&y={{$y}}&z={{$z}}{key_suffix}",
            group="自建谷歌直连",
            category="satellite-imagery",
            network_route="china-direct",
            map_id=830,
            min_zoom=1,
            max_zoom=21,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            image_format=FMT_JPG,
            port=resolved_port,
            use_https=use_https,
            overlay_id_1=831,
            overlay_id_2=831,
            is_satellite=True,
            is_overlay=False,
            origin="self-hosted-worker",
            region="global",
            notes="通过自建 Cloudflare Workers 国内直连谷歌无偏移卫星，自动绑定叠加 831",
        ),
        MapSource(
            name="【自建直连】谷歌透明路网注记（无偏移 WGS84·叠加层）",
            host=host_only,
            url_path=f"/vt?lyrs=h&hl=zh-CN&x={{$x}}&y={{$y}}&z={{$z}}{key_suffix}",
            group="自建谷歌直连",
            category="overlays-thematic",
            network_route="china-direct",
            map_id=831,
            min_zoom=1,
            max_zoom=20,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            image_format=FMT_PNG,
            port=resolved_port,
            use_https=use_https,
            is_satellite=False,
            is_overlay=True,
            origin="self-hosted-worker",
            region="global",
            notes="通过自建 Workers 直连谷歌透明 PNG 路网，配合 830 使用",
        ),
        MapSource(
            name="【自建直连】谷歌卫星混合（无偏移 WGS84·单层备用）",
            host=host_only,
            url_path=f"/vt?lyrs=y&hl=zh-CN&x={{$x}}&y={{$y}}&z={{$z}}{key_suffix}",
            group="自建谷歌直连",
            category="satellite-imagery",
            network_route="china-direct",
            map_id=832,
            min_zoom=1,
            max_zoom=21,
            projection=PROJ_WEBMERCATOR_GLOBAL,
            image_format=FMT_JPG,
            port=resolved_port,
            use_https=use_https,
            is_satellite=True,
            is_overlay=False,
            origin="self-hosted-worker",
            region="global",
            notes="单层直出无偏移谷歌卫星+路网混合影像，节省 50% Worker 额度",
        ),
        MapSource(
            name="【自建直连】谷歌卫星+高德路网（GCJ-02 国内对齐）",
            host=host_only,
            url_path=f"/vt?lyrs=s&hl=zh-CN&gl=cn&x={{$x}}&y={{$y}}&z={{$z}}{key_suffix}",
            group="自建谷歌直连",
            category="satellite-imagery",
            network_route="china-direct",
            map_id=840,
            min_zoom=1,
            max_zoom=21,
            projection=PROJ_WEBMERCATOR_CHINA,
            image_format=FMT_JPG,
            port=resolved_port,
            use_https=use_https,
            overlay_id_1=841,
            overlay_id_2=841,
            is_satellite=True,
            is_overlay=False,
            origin="self-hosted-worker",
            region="china",
            notes="通过自建 Workers 直连谷歌火星卫星，自动绑定叠加 841 高德直连极速路网",
        ),
        MapSource(
            name="【国内直连】高德透明路网注记（配合 840·GCJ-02）",
            host="webst0{$serverpart}.is.autonavi.com",
            url_path="/appmaptile?style=8&x={$x}&y={$y}&z={$z}",
            group="自建谷歌直连",
            category="overlays-thematic",
            network_route="china-direct",
            map_id=841,
            min_zoom=1,
            max_zoom=18,
            projection=PROJ_WEBMERCATOR_CHINA,
            image_format=FMT_PNG,
            port=80,
            use_https=False,
            serverpart_start=1,
            serverpart_end=4,
            is_satellite=False,
            is_overlay=True,
            origin="china-direct-amap",
            region="china",
            notes="直连高德 HTTP 极速透明路网（不消耗 Worker 额度），配合 840 使用",
        ),
        MapSource(
            name="【自建直连】谷歌卫星混合（GCJ-02·单层备用）",
            host=host_only,
            url_path=f"/vt?lyrs=y&hl=zh-CN&gl=cn&x={{$x}}&y={{$y}}&z={{$z}}{key_suffix}",
            group="自建谷歌直连",
            category="satellite-imagery",
            network_route="china-direct",
            map_id=842,
            min_zoom=1,
            max_zoom=21,
            projection=PROJ_WEBMERCATOR_CHINA,
            image_format=FMT_JPG,
            port=resolved_port,
            use_https=use_https,
            is_satellite=True,
            is_overlay=False,
            origin="self-hosted-worker",
            region="china",
            notes="单层直出 GCJ-02 谷歌卫星+中文路网混合影像",
        ),
    ]


def write_proxy_qr_bundle(
    out_dir: Path,
    proxy_host: str,
    access_key: str = "",
    use_https: bool = True,
    port: int | None = None,
    verify: bool = False,
    timeout: float = 10.0,
    probe_fn: Callable[[MapSource, float], ProbeResult] | None = None,
) -> dict[str, Any]:
    """Build and save 6 scannable OvitalMap QR PNGs + JSON manifest for a self-hosted Workers proxy."""
    sources = build_proxy_google_sources(
        proxy_host=proxy_host,
        access_key=access_key,
        use_https=use_https,
        port=port,
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    from .performance import Plan
    prober = probe_fn or Plan({}).mirror

    entries: list[dict[str, Any]] = []
    for src in sources:
        if verify:
            res = prober(src, timeout)
            src.alive = res.alive
            src.latency_ms = res.latency_ms
            src.http_status = res.http_status
            src.detected_mime = res.detected_mime
            src.tile_bytes = res.tile_bytes
            src.probe_error = res.error
            src.verified_at = res.verified_at
        qr_path = out_dir / f"{src.map_id}.png"
        payload = write_ovobj_qr_png(qr_path, src, scale=8, border=4)
        entries.append(
            {
                "map_id": src.map_id,
                "name": src.name,
                "overlay_id": src.overlay_id_2,
                "qr_png": str(qr_path),
                "ovobj_qr": payload,
                "ovital_url": src.full_ovital_url,
                "alive": src.alive if verify else None,
                "latency_ms": src.latency_ms if verify else None,
                "error": src.probe_error if verify else "",
            }
        )

    manifest = {
        "proxy_host": proxy_host,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "verified": verify,
        "count": len(entries),
        "entries": entries,
    }
    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return manifest
