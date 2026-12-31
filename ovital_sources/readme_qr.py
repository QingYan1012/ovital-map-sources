"""Build the visible README gallery from the same records as the map packs."""
import json
from pathlib import Path

from .qr_codec import render_qr_png

DISPLAY_SIZE = 224

# Each row starts with the shared overlay. The last column can be a standalone map.
ROWS = (
    ("海外网络 · Google", "WGS84", ((811, "谷歌路网"), (810, "谷歌卫星"), (812, "谷歌混合"))),
    ("国内网络 · 高德", "GCJ-02", ((801, "高德路网"), (800, "高德卫星"), (201, "高德电子地图"))),
    ("全球影像 · Esri 与 Bing", "WGS84", ((803, "地名注记"), (802, "Esri 卫星"), (804, "Bing 卫星"))),
    ("中国区域 · Google 与高德", "GCJ-02", ((821, "高德路网"), (820, "谷歌卫星"), (822, "谷歌混合"))),
)


def _image(root, layer, path):
    # Keep the full square PNG and its quiet zone. Only the README scales it.
    with (root / path).open("rb") as stream:
        header = stream.read(24)
    if len(header) != 24 or not header.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    width = int.from_bytes(header[16:20], "big")
    if not width or width % 8 or header[16:20] != header[20:24]:
        return None
    return layer, path.as_posix()


def gallery_files(root: Path, subscription: dict) -> dict:
    """Ignore old PNGs left behind when a layer disappears from the current feed."""
    feed = root / "dist/google-road-overlay.json"
    layers = json.loads(feed.read_text(encoding="utf8"))["sources"] if feed.exists() else []
    images = {}
    for layer in layers:
        mid = layer["map_id"]
        path = Path(f"dist/qr/google-road-overlay/{mid}.png")
        if isinstance(mid, int) and (root / path).is_file():
            images[mid] = _image(root, layer, path)

    for layer in subscription["sources"]:
        if (layer["map_id"] == 201 and "高德" in layer["name"]
                and not layer.get("is_overlay") and not layer.get("requires_key")
                and not layer.get("overlay_id_1") and not layer.get("overlay_id_2")
                and layer.get("projection_code") == 1 and layer.get("ovobj_qr")):
            path = Path("dist/qr/common/201.png")
            (root / path).parent.mkdir(parents=True, exist_ok=True)
            png = render_qr_png(layer["ovobj_qr"])
            if not (root / path).exists() or (root / path).read_bytes() != png:
                (root / path).write_bytes(png)
            images[201] = _image(root, layer, path)
            break
    return {mid: entry for mid, entry in images.items() if entry}


def gallery(images):
    lines = ['<a id="common-qr"></a>', "", "## 📱 常用图源二维码", "",
             "**组合地图**先扫路网或注记，再扫同组底图。**单层地图**只扫一张。点击二维码可打开原图。",
             "", "海外网络优先选 Google，国内网络优先选高德。每个编号只需导入一次，路网和底图请按同一行配对。详见[分网络推荐](#network-overlays)。", ""]
    combinations = []
    for title, grid, entries in ROWS:
        overlay = entries[0][0]
        cells = []
        for mid, name in entries:
            if mid not in images:
                continue
            layer, path = images[mid]
            if layer["projection_code"] != (1 if grid == "GCJ-02" else 0):
                continue
            if bool(layer.get("is_overlay")) != (mid == overlay):
                continue
            refs = {layer.get(k) for k in ("overlay_id_1", "overlay_id_2")} - {None, 0}
            if mid in (800, 802, 804, 810, 820) and not refs:
                continue
            if refs:
                if refs != {overlay} or not cells or cells[0][0] != overlay:
                    continue
                role = "🔵 第二步"
                combinations.append(f"| {name} · {grid} | {overlay} | {mid} |")
            else:
                role = "🟢 第一步" if mid == overlay else "🟣 单层导入"
            if mid == 803:
                if "Esri" in layer["name"]:
                    name = "Esri 地名注记"
                elif "天地图" in layer["name"]:
                    name = "天地图注记"
            picture = (f'[<img src="{path}" width="{DISPLAY_SIZE}" alt="{mid} {name} {grid}">]({path})'
                       f'<br>`{mid}` · {grid}<br>**{role}**')
            cells.append((mid, name, picture))
        if not cells:
            continue
        lines += [f"### {title} · {grid}", "",
                  "| " + " | ".join(name for _, name, _ in cells) + " |",
                  "| " + " | ".join(":---:" for _ in cells) + " |",
                  "| " + " | ".join(img for _, _, img in cells) + " |", ""]
    if combinations:
        lines += ["<details><summary>查看卫星与路网配对编号</summary>", "", "| 底图 | 先扫 | 再扫 |",
                  "| --- | :---: | :---: |", *combinations, "", "</details>", ""]
    lines += ["[查看各平台导入步骤](#import) · [更多图源](#sources) · [下载与订阅](#download)", ""]
    return lines
