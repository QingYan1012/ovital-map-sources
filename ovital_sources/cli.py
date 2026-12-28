"""Command-line interface for collecting, deduplicating, probing, and publishing OvitalMap sources."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from . import admission
from .collector import collect_all, load_previous_live_sources
from .intake import Intake
from .composites import resolve_composite_pack, build_and_write_composite_pack, write_proxy_qr_bundle
from .deduplicator import assign_map_ids, deduplicate_sources, load_map_id_registry, save_map_id_registry
from .health_tracker import load_health_ledger, partition_probe_targets, reconcile_health, save_health_ledger
from .live_versions import apply_live_versions, refresh_live_versions, save_live_versions
from .normalize import migrate_tencent_canonical_keys
from .overlay_binder import bind_default_road_overlays
from .ovmap_codec import read_ovmap_file
from .prober import probe_all
from .publisher import DEFAULT_BRANCH, DEFAULT_REPO_SLUG, publish_all


def _default_root() -> Path:
    return Path(__file__).resolve().parent.parent


def check_publication(previous: Path, live_count: int, stats: dict[str, int]) -> None:
    """Stop unattended publication on empty remote intake or a major drop."""
    if not any(n > 0 for key, n in stats.items() if key.startswith(("github:", "discover:"))):
        raise ValueError("No remote sources collected. Check upstream jobs before publishing.")
    baseline = len(json.loads(previous.read_text(encoding="utf-8"))["sources"]) if previous.exists() else 0
    if not live_count or live_count * 5 < baseline * 4:
        raise ValueError(f"Publication blocked: {baseline} previous, {live_count} live. Review source loss.")


def label_wayback(live) -> None:
    """Reclassify rolling releases retained from previous subscriptions."""
    releases = []
    for src in live:
        match = re.fullmatch(r"Esri Wayback 最新卫星影像 \((\d{4}-\d{2}-\d{2})\)", src.name)
        if match:
            releases.append((match[1], src))
    latest = max((date for date, _ in releases), default=None)
    for date, src in releases:
        if date != latest:
            src.name = f"Esri Wayback 历史卫星影像 ({date})"
            src.group, src.category = "历史影像", "historical-imagery"
            src.notes = f"Esri 官方 Wayback 历史存档影像（发布日期 {date}）"


def cmd_build(args: argparse.Namespace) -> int:
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as pool:
        return _build(args, pool)


def _build(args, pool):
    from .performance import Plan, reuse_recent
    from .discovery_cache import DiscoveryCache
    if args.discover_max_repos is None:
        args.discover_max_repos = {"quick": 6, "full": 24, "deep": 60}[args.mode]
    if not 0 <= args.discover_max_repos <= 100:
        raise ValueError("discover-max-repos must be in 0..100")
    root = Path(args.root).resolve()
    curated_path = root / "data" / "curated_sources.json"
    keyed_path = root / "data" / "keyed_templates.json"
    seeds_path = root / "data" / "discovery_seeds.json"
    registry_path = root / "data" / "discovered_upstreams.json"
    prev_sub_path = root / "dist" / "subscription.json"
    versions_path = root / "dist" / "live-versions.json"
    health_path = root / "data" / "source_health.json"
    extra_dir = Path(args.extra_ovmap_dir).resolve() if args.extra_ovmap_dir else None

    print("[0/4] Refreshing live upstream versions (Google kh/v, Bing g=, Sentinel-2)...", flush=True)
    ledger = load_health_ledger(health_path)
    migrate_tencent_canonical_keys(ledger)
    plan = Plan(ledger, args.max_per_host, args.workers)
    live_versions = plan.timed("versions", refresh_live_versions,
        seed_path=versions_path,
        skip_probe=args.skip_probe,
        timeout=min(args.timeout, 6.0),
    )
    print(
        f"      Live versions: Google kh/v={live_versions.google_kh_version}, "
        f"Bing g={live_versions.bing_generation}, Sentinel-2={live_versions.sentinel2_year}",
        flush=True,
    )

    print("[1/4] Collecting & autonomously discovering latest public map sources...", flush=True)
    audit = Intake()
    audit.cache = DiscoveryCache(root, plan)
    google_spec = root / "data" / "google_overlay_spec.json"
    if google_spec.exists():
        pack = pool.submit(plan.timed, "composite", resolve_composite_pack, google_spec,
                           plan.mirror, args.timeout, args.skip_probe, live_versions)
    collected, origin_stats = plan.timed("collect", collect_all,
        audit=audit,
        curated_path=curated_path,
        include_remote=not args.no_remote,
        extra_ovmap_dir=extra_dir,
        enable_discover=not args.no_discover,
        seeds_path=seeds_path,
        registry_path=registry_path,
        previous_subscription_path=None if args.fresh else prev_sub_path,
        discover_max_repos=args.discover_max_repos,
    )
    for key, count in origin_stats.items():
        if key.startswith(("github:", "discover:")) and count == 0:
            print(f"::warning::No sources returned by {key}", file=sys.stderr)
    upgraded = apply_live_versions(collected, live_versions)
    print(f"      Collected {len(collected)} raw sources (upgraded {upgraded} version-pinned URLs): {origin_stats}", flush=True)

    print("[2/4] Deduplicating and normalizing endpoints...", flush=True)
    unique, removed = plan.timed("dedup", deduplicate_sources, collected)
    if not args.skip_probe and not args.no_remote:
        from . import satellite
        cities = pool.submit(plan.timed, "satellite", satellite.refresh, root, unique, persist=False)
    print(f"      Unique candidates: {len(unique)} (removed {removed} duplicates)", flush=True)

    prior = load_previous_live_sources(prev_sub_path)
    map_ids_path = root / "data/map_ids.json"
    map_id_registry = load_map_id_registry(map_ids_path)
    migrate_tencent_canonical_keys(map_id_registry.setdefault("ids", {}))
    history_path = root / "dist/admission.json"
    last = json.loads(history_path.read_text(encoding="utf8")) if history_path.exists() else {}
    # Snapshot before reconciliation adds first-seen candidates to the ledger.
    known_keys = set(ledger) | set(map_id_registry["ids"]) | {admission.identity(s) for s in prior}
    outcomes = {}
    reused = []
    old_reviews = {r["key"]: r for r in last.get("rows", [])}
    if args.guard_publish and args.skip_probe:
        raise ValueError("--guard-publish requires live probing")
    if args.skip_probe:
        print("[3/4] Skipping live probing (--skip-probe)...", flush=True)
        for s in unique:
            s.alive = True
        live, dead = unique, []
    else:
        to_probe, deferred = partition_probe_targets(unique, ledger)
        if args.mode == "deep":
            protected = [s for s in deferred if any(v in s.probe_error for v in ("401", "429", "requires_api_key"))]
            blocked = {id(s) for s in protected}
            to_probe, deferred = [s for s in unique if id(s) not in blocked], protected
        elif args.mode == "quick" and not args.fresh:
            to_probe, reused = reuse_recent(to_probe, prior, ledger, prev_sub_path, reviews=old_reviews)
        args.workers = plan.prepare(to_probe, args.workers)
        plan.counts.update(workers=args.workers, reused=len(reused), deferred=len(deferred),
                           tested=len(to_probe))
        print(
            f"[3/4] Live-probing {len(to_probe)}/{len(unique)} tile servers "
            f"(deferred {len(deferred)} chronic failures; workers={args.workers}, timeout={args.timeout}s)...",
            flush=True,
        )

        def _progress(done: int, total: int, src) -> None:
            if done % 25 == 0 or done == total:
                status = f"OK {src.latency_ms}ms" if src.alive else f"DEAD ({src.probe_error})"
                print(f"      [{done:3d}/{total}] {src.name[:32]:<32} -> {status}", flush=True)

        if to_probe:
            plan.timed("probe", probe_all, to_probe, plan=plan,
                max_workers=args.workers,
                timeout=args.timeout,
                max_per_host=args.max_per_host,
                on_progress=_progress,
            )
        reviews = plan.timed("admission", admission.assess, to_probe, prior, ledger,
                             map_id_registry["ids"], last, args.timeout, args.workers,
                             deep=args.mode == "deep", plan=plan)
        # Capture the actual probe decision before grace preservation changes alive.
        outcomes.update({id(s): "passed" if s.alive else "failed" for s in to_probe})
        outcomes.update({id(s): "deferred" for s in deferred})
        live, dead, hstats = reconcile_health(to_probe, ledger, previous=prior)
        outcomes.update({id(s): "reused" for s in reused})
        if reused:
            keep = {id(s) for s in live + reused}
            live = [s for s in unique if id(s) in keep]
        dead.extend(deferred)
        if args.guard_publish:
            check_publication(prev_sub_path, len(live), origin_stats)
        print(
            f"      Probe complete: {len(live)} live ({hstats['grace_preserved']} grace-preserved), "
            f"{len(dead)} dead (health ledger: {hstats['tracked_total']} tracked)"
        )

    intake = audit.results(unique, outcomes, known_keys)
    label_wayback(live)
    assign_map_ids(live, registry=map_id_registry)
    if not args.skip_probe:
        if args.guard_publish:
            admission.guard_retention(prior, live)
        result = admission.report(to_probe, reviews, live, last)
        for source in reused:
            key = admission.fingerprint(source)
            row = dict(old_reviews.get(key, {}))
            row.update(key=key, id=source.map_id, name=source.name, kind="持续在线",
                       status="复用实测", reasons=[], projection=source.projection)
            result["rows"].append(row)
        if reused:
            result["counts"]["复用实测"] = len(reused)
        plan.counts["recovered"] = sum(r["kind"] == "恢复上线" for r in result["rows"])
        result["deferred"] = len(deferred)
        intake["admission"] = admission.summary(result)
        save_health_ledger(health_path, ledger)
    save_map_id_registry(map_ids_path, map_id_registry)
    # Reuse previous bindings only when both local IDs still exist on a compatible grid.
    previous = {s.map_id:s for s in audit.groups.get("previous_live_pool", []) if s.map_id}
    current = {s.map_id:s for s in live}
    for base in live:
        prior = previous.get(base.map_id)
        if not prior:
            continue
        for field in ("overlay_id_1","overlay_id_2"):
            target = getattr(prior,field)
            if not target or getattr(base,field) not in (0,target):
                continue
            ov = current.get(target)
            valid = (ov and ov.is_overlay and ov.projection==base.projection and base is not ov
                     and ov.region in ("global", "", base.region)
                     and max(ov.min_zoom,base.min_zoom)<=min(ov.max_zoom,base.max_zoom))
            setattr(base,field,target if valid else 0)
    ov_stats = bind_default_road_overlays(live)
    print(
        f"      Auto-bound road overlays for {ov_stats['bound_count']}/{ov_stats['imagery_count']} imagery sources "
        f"(from {ov_stats['overlay_count']} live transparent road overlays)",
        flush=True,
    )

    # Build self-healing Google+Road composite overlay pack (failover-verified)
    extra_packs = []
    google_spec = root / "data" / "google_overlay_spec.json"
    if google_spec.exists():
        print("[3.5/4] Resolving self-healing Google+Road overlay composite pack...", flush=True)
        gfeed = build_and_write_composite_pack(
            root_dir=root,
            resolution=pack.result(),
            spec_path=google_spec,
            repo_slug=args.repo,
            branch=args.branch,
            timeout=args.timeout,
            skip_probe=args.skip_probe,
            live_versions=live_versions,
        )
        print(
            f"        google-road-overlay.ovmap: {gfeed['live_count']}/{gfeed['total_slots']} live "
            f"({gfeed['ovmap']['bytes']} bytes)",
            flush=True,
        )
        extra_packs.append(
            {
                "id": gfeed["pack_id"],
                "label": "谷歌卫星+路网叠加双组合（无偏移+高德对齐）",
                "filename": gfeed["ovmap"]["filename"],
                "rel_path": gfeed["ovmap"]["rel_path"],
                "count": gfeed["live_count"],
                "bytes": gfeed["ovmap"]["bytes"],
                "raw_url": gfeed["ovmap"]["raw_url"],
                "cdn_url": gfeed["ovmap"]["cdn_url"],
            }
        )

    if not args.skip_probe and not args.no_remote:
        from . import satellite
        index = cities.result()
        print("Sentinel-2 city catalogues:", sum(bool(c["items"]) for c in index["cities"]))
        from . import nasa_latest
        if set(nasa_latest.PRODUCTS).intersection(map_id_registry["ids"].values()):
            raise ValueError("NASA backup ID conflicts with a registered source")
        snapshot = plan.timed("nasa", nasa_latest.scan, timeout=min(7, args.timeout))
        nasa_latest.write_outputs(root, snapshot)
        verified = [dict(s.to_subscription_dict(), imagery=satellite.annotation(s))
                    for s in live if s.daily_check and not s.probe_error]
        index["bundle"] = satellite.write_bundle(root, verified, snapshot["sources"])
        (root / "dist/satellite.json").write_text(json.dumps(index, ensure_ascii=False,
            separators=(",", ":")) + "\n", encoding="utf8")
        print("NASA Aqua backups (UTC):", {r["map_id"]:r["imagery_date"] for r in snapshot["sources"]})
    save_live_versions(versions_path, live_versions)

    print("[4/4] Publishing .ovmap packs, JSON subscription feeds, QGIS XML, portal & README...", flush=True)
    sub = publish_all(
        root_dir=root,
        live_sources=live,
        dead_sources=dead,
        origin_stats=origin_stats,
        collected_count=len(collected),
        dedup_removed_count=removed,
        keyed_templates_path=keyed_path,
        repo_slug=args.repo,
        branch=args.branch,
        extra_packs=extra_packs,
        live_versions=live_versions.to_dict(),
        health_ledger=ledger, intake=intake,
        performance=None if args.skip_probe else (plan, args.mode),
    )
    if not args.skip_probe:
        if not args.no_remote:
            from .endpoint_review import write_report
            write_report(root / "dist/endpoint-review.json", unique, reviews, live, ledger)
        history_path.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf8")
    intake["mode"] = "skip_probe" if args.skip_probe else "live"
    intake["generated_at"] = sub["meta"]["generated_at"]
    (root/"dist/discovery-report.json").write_text(
        json.dumps(intake,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(
        f"Done! Published {sub['meta']['live_count']} live sources across "
        f"{len(sub['ovmap_packs'])} .ovmap packs in {root / 'dist'}"
    )
    return 0


def cmd_decode(args: argparse.Namespace) -> int:
    path = Path(args.file)
    sources = read_ovmap_file(path)
    if args.json:
        print(json.dumps([s.to_subscription_dict() for s in sources], ensure_ascii=False, indent=2))
    else:
        print(f"{path.name}: {len(sources)} custom maps")
        for s in sources:
            print(
                f"  [{s.map_id:3d}] {s.name} ({s.group}) | Z{s.min_zoom}-{s.max_zoom} | "
                f"proj={s.projection} | sp={s.serverpart_spec or '-'} | {s.full_ovital_url}"
            )
    return 0


def cmd_build_google_overlay(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    spec_path = root / "data" / "google_overlay_spec.json"
    versions_path = root / "dist" / "live-versions.json"
    live_versions = refresh_live_versions(
        seed_path=versions_path,
        skip_probe=args.skip_probe,
        timeout=min(args.timeout, 6.0),
    )
    save_live_versions(versions_path, live_versions)
    feed = build_and_write_composite_pack(
        root_dir=root,
        spec_path=spec_path,
        repo_slug=args.repo,
        branch=args.branch,
        timeout=args.timeout,
        skip_probe=args.skip_probe,
        live_versions=live_versions,
    )
    print(
        f"Built {feed['ovmap']['rel_path']} ({feed['live_count']}/{feed['total_slots']} live, "
        f"{feed['ovmap']['bytes']} bytes)",
        flush=True,
    )
    for slot in feed["slots_audit"]:
        status = f"OK ({slot['active_mirror']}, {slot.get('latency_ms')}ms)" if slot["alive"] else "DEAD"
        ov_str = f" overlay->{slot['overlay_id']}" if slot.get("overlay_id") else ""
        print(f"  [{slot['map_id']}] {slot['name']}{ov_str} -> {status}", flush=True)
    return 0


def cmd_build_proxy_qr(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    out_dir = Path(args.out_dir).resolve() if args.out_dir else (root / "dist" / "qr" / "custom-proxy")
    manifest = write_proxy_qr_bundle(
        out_dir=out_dir,
        proxy_host=args.host,
        access_key=args.key,
        use_https=not args.http,
        port=args.port,
        verify=args.verify,
        timeout=args.timeout,
    )
    print(f"Generated {manifest['count']} OvitalMap QR PNGs for {args.host} in {out_dir}", flush=True)
    for item in manifest["entries"]:
        ov = f" overlay->{item['overlay_id']}" if item["overlay_id"] else ""
        if args.verify:
            st = f"OK {item['latency_ms']}ms" if item["alive"] else f"FAIL ({item['error']})"
            print(f"  [{item['map_id']}] {item['name']}{ov} -> {st} ({item['qr_png']})", flush=True)
        else:
            print(f"  [{item['map_id']}] {item['name']}{ov} -> {item['qr_png']}", flush=True)
    return 0


def cmd_discover(args: argparse.Namespace) -> int:
    from .discoverer import discover_web_sources

    root = Path(args.root).resolve()
    sources, stats = discover_web_sources(
        seeds_path=root / "data" / "discovery_seeds.json",
        registry_path=root / "data" / "discovered_upstreams.json",
        max_repos=args.max_repos,
    )
    unique, removed = deduplicate_sources(sources)
    print(f"Discovery complete: {len(sources)} raw -> {len(unique)} unique (removed {removed} dups)")
    print(f"Stats: {json.dumps(stats, ensure_ascii=False)}")
    for s in unique[:40]:
        print(f"  - [{s.origin}] {s.name} -> {s.full_ovital_url}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ovital-sources",
        description="OvitalMap (奥维互动地图) public map source aggregator, deduplicator, live prober & publisher",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_build = sub.add_parser("build", help="Collect, discover, deduplicate, probe, and publish subscription outputs")
    p_build.add_argument("--root", default=str(_default_root()), help="Project root directory")
    p_build.add_argument("--repo", default=DEFAULT_REPO_SLUG, help="GitHub repo slug (owner/name)")
    p_build.add_argument("--branch", default=DEFAULT_BRANCH, help="Git branch for raw/CDN links")
    p_build.add_argument("--no-remote", action="store_true", help="Only load local curated sources")
    p_build.add_argument("--no-discover", action="store_true", help="Disable autonomous GitHub/web discovery")
    p_build.add_argument("--guard-publish", action="store_true",
                         help="Require remote results and at least 80%% of previous live count")
    p_build.add_argument("--fresh", action="store_true", help="Ignore previous dist/subscription.json pool")
    p_build.add_argument("--mode", choices=("quick", "full", "deep"), default="full")
    p_build.add_argument("--discover-max-repos", type=int, default=None, help="Max GitHub repos to crawl during discovery")
    p_build.add_argument("--extra-ovmap-dir", default="", help="Optional directory of extra .ovmap files")
    p_build.add_argument("--skip-probe", action="store_true", help="Skip live HTTP tile probing")
    p_build.add_argument("--workers", type=int, default=80, help="Concurrent probe worker threads")
    p_build.add_argument("--max-per-host", type=int, default=4, help="Max concurrent probes per host")
    p_build.add_argument("--timeout", type=float, default=8.0, help="Per-request HTTP timeout in seconds")
    p_build.set_defaults(func=cmd_build)

    p_disc = sub.add_parser("discover", help="Run autonomous GitHub & web discovery and preview candidates")
    p_disc.add_argument("--root", default=str(_default_root()), help="Project root directory")
    p_disc.add_argument("--max-repos", type=int, default=10, help="Max GitHub repos to crawl")
    p_disc.set_defaults(func=cmd_discover)

    p_g = sub.add_parser(
        "build-google-overlay",
        help="Probe mirrors and build self-healing Google Satellite + Road Overlay .ovmap pack",
    )
    p_g.add_argument("--root", default=str(_default_root()), help="Project root directory")
    p_g.add_argument("--repo", default=DEFAULT_REPO_SLUG, help="GitHub repo slug (owner/name)")
    p_g.add_argument("--branch", default=DEFAULT_BRANCH, help="Git branch for raw/CDN links")
    p_g.add_argument("--timeout", type=float, default=10.0, help="Per-request HTTP timeout in seconds")
    p_g.add_argument("--skip-probe", action="store_true", help="Skip live HTTP tile probing")
    p_g.set_defaults(func=cmd_build_google_overlay)

    p_pq = sub.add_parser(
        "build-proxy-qr",
        help="Generate 6 native OvitalMap QR PNGs for your self-hosted Cloudflare Workers Google tile proxy",
    )
    p_pq.add_argument("--host", required=True, help="Your custom Cloudflare Workers domain (e.g. tiles.example.org)")
    p_pq.add_argument("--key", default="", help="ACCESS_KEY configured in Cloudflare Worker secret (required by fail-closed Worker)")
    p_pq.add_argument("--http", action="store_true", help="Use HTTP instead of HTTPS (default: HTTPS)")
    p_pq.add_argument("--port", type=int, default=None, help="Optional custom port")
    p_pq.add_argument("--out-dir", default="", help="Output directory for QR PNGs (default: dist/qr/custom-proxy)")
    p_pq.add_argument("--verify", action="store_true", help="Live-probe the deployed Worker tiles before finishing")
    p_pq.add_argument("--timeout", type=float, default=10.0, help="HTTP probe timeout in seconds")
    p_pq.add_argument("--root", default=str(_default_root()), help="Project root directory")
    p_pq.set_defaults(func=cmd_build_proxy_qr)

    p_dec = sub.add_parser("decode", help="Decode and inspect a native .ovmap binary file")
    p_dec.add_argument("file", help="Path to .ovmap file")
    p_dec.add_argument("--json", action="store_true", help="Output JSON format")
    p_dec.set_defaults(func=cmd_decode)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
