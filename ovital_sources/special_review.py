"""Keep original review evidence separate from each build's current observations."""
import json
from .admission import fingerprint


def attach(root, report, sources, folder):
    archive = root / "data/review-15.json"
    export = root / "dist/review-15.json"
    path = archive if archive.is_file() else export
    if not path.is_file():
        return
    payload = path.read_bytes()
    records = json.loads(payload)["rows"]
    live = {r["id"]: r for r in report.get("admission", {}).get("rows", []) if r.get("id")}
    result = []
    for r in records:
        mid = r["id"]
        src = sources.get(mid)
        linked = src is not None and fingerprint(src) == r["key"]
        if not src:
            state = "本期未收录"
        elif not linked:
            state = "配置已变更"
        elif mid in live:
            state = live[mid]["status"]
        elif report.get("admission", {}).get("mode") == "live":
            state = "常规测活"
        else:
            state = "本轮未复核"
        result.append(dict(id=mid, name=r["name"], status=r["status"], note=r["note"],
                           checked=r["checked"][:10], current=state, linked=linked))
    report["special"] = result
    if folder == root / "dist" and (not export.exists() or export.read_bytes() != payload):
        export.write_bytes(payload)
