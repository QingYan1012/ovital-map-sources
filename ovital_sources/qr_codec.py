"""Native OvitalMap `ovobj?t=37` QR code encoder/decoder and pure-Python ISO 18004 PNG QR renderer.

Unlike `.ovmap` binary archives (which require Ovital's closed-source 16-byte trailer signature
on recent desktop clients), OvitalMap's official `ovobj?t=37&...` QR payload format is completely
open, unsigned, and natively accepted by:
  - OvitalMap Desktop (PC): 自定义地图 -> 自定义地图管理 -> 扫描二维码 (supports selecting local PNG!)
  - OvitalMap Mobile (Android / iOS): 扫一扫 / 相册识别二维码

Verified byte-for-byte against official OvitalMap QR exports:
  - Custom Base64 alphabet: '+' -> '_', '/' -> '-', no '=' padding
  - Fields:
      t=37         : Custom map object type
      id=<int>     : Custom map ID (200..999)
      na=<b64>     : UTF-8 map name
      po=<0|1>     : Protocol (0=HTTP, 1=HTTPS)
      pn=<0|1|2>   : Projection (0/omitted=WGS84, 1=GCJ-02 China, 2=LatLon)
      ml=<int>     : Max zoom (omitted when 18)
      mt=<1>       : Base map flag (1 for base/satellite, omitted for transparent overlays)
      mf=<3>       : Format (3=JPG, omitted/4=PNG)
      pt=<int>     : Port (443 for HTTPS, omitted for HTTP 80)
      hs=<int>     : serverpart_start (omitted when 0; ASCII code e.g. 97 for 'a')
      he=<int>     : serverpart_end (omitted when 0; ASCII code e.g. 99 for 'c')
      oy=1&df=...  : Overlay binding `oy=1&df=<ov1>,16777215,<ov2>,16777215`
      hn=<b64>     : UTF-8 host template
      ul=<b64>     : UTF-8 URL path template
"""

from __future__ import annotations

import base64
import struct
import urllib.parse
import zlib
from pathlib import Path

from .models import FMT_JPG, FMT_PNG, MapSource


# ---------------------------------------------------------------------------
# OvitalMap `ovobj?t=37` URL payload codec
# ---------------------------------------------------------------------------


def ovital_b64encode(text: str) -> str:
    """Encode UTF-8 string with OvitalMap's custom URL-safe Base64 ('+'->'_', '/'->'-', no '=')."""
    return (
        base64.b64encode(text.encode("utf-8"))
        .decode("ascii")
        .rstrip("=")
        .replace("+", "_")
        .replace("/", "-")
    )


def ovital_b64decode(token: str) -> str:
    """Decode OvitalMap's custom Base64 string back to UTF-8 text."""
    std = token.replace("_", "+").replace("-", "/")
    std += "=" * (-len(std) % 4)
    return base64.b64decode(std).decode("utf-8")


def encode_ovobj_qr(src: MapSource) -> str:
    """Encode a MapSource into an official OvitalMap `ovobj?t=37&...` QR payload string."""
    parts: list[str] = [
        "t=37",
        f"id={int(src.map_id)}",
        f"na={ovital_b64encode(src.name)}",
        f"po={1 if src.use_https else 0}",
    ]
    if src.projection:
        parts.append(f"pn={int(src.projection)}")
    if src.max_zoom != 18:
        parts.append(f"ml={int(src.max_zoom)}")
    if not src.is_overlay:
        parts.append("mt=1")
    if src.image_format == FMT_JPG:
        parts.append("mf=3")
    default_port = 80
    if src.use_https or src.port != default_port:
        parts.append(f"pt={int(src.port)}")
    if src.serverpart_end > 0:
        if src.serverpart_start > 0:
            parts.append(f"hs={int(src.serverpart_start)}")
        parts.append(f"he={int(src.serverpart_end)}")
    if src.overlay_id_1 or src.overlay_id_2:
        ov1 = int(src.overlay_id_1 or src.overlay_id_2)
        ov2 = int(src.overlay_id_2 or src.overlay_id_1)
        parts.append("oy=1")
        parts.append(f"df={ov1},16777215,{ov2},16777215")
    parts.append(f"hn={ovital_b64encode(src.host)}")
    parts.append(f"ul={ovital_b64encode(src.url_path)}")
    return "ovobj?" + "&".join(parts)


def decode_ovobj_qr(payload: str, origin: str = "ovobj-qr") -> MapSource:
    """Decode an official OvitalMap `ovobj?t=37&...` QR payload into a MapSource."""
    text = payload.strip()
    if not text.startswith("ovobj?"):
        raise ValueError("QR payload must start with 'ovobj?'")
    qs = dict(urllib.parse.parse_qsl(text[6:], keep_blank_values=True))
    if qs.get("t") != "37":
        raise ValueError(f"Unsupported ovobj type: {qs.get('t')!r}")
    if "hn" not in qs or "ul" not in qs:
        raise ValueError("Missing required hn/ul fields in ovobj QR payload")

    map_id = int(qs.get("id", "0"))
    name = ovital_b64decode(qs["na"]) if qs.get("na") else f"CustomMap_{map_id}"
    host = ovital_b64decode(qs["hn"])
    url_path = ovital_b64decode(qs["ul"])
    use_https = qs.get("po") == "1"
    port = int(qs.get("pt", "443" if use_https else "80"))
    projection = int(qs.get("pn", "0"))
    max_zoom = int(qs.get("ml", "18"))
    is_overlay = qs.get("mt") != "1"
    image_format = FMT_JPG if qs.get("mf") == "3" else FMT_PNG
    sp_start = int(qs.get("hs", "0"))
    sp_end = int(qs.get("he", "0"))

    ov1 = ov2 = 0
    if qs.get("oy") == "1" and qs.get("df"):
        df_parts = [p.strip() for p in qs["df"].split(",")]
        if len(df_parts) >= 1 and df_parts[0].isdigit():
            ov1 = int(df_parts[0])
        if len(df_parts) >= 3 and df_parts[2].isdigit():
            ov2 = int(df_parts[2])

    return MapSource(
        name=name,
        host=host,
        url_path=url_path,
        map_id=map_id,
        min_zoom=1,
        max_zoom=max_zoom,
        projection=projection,
        image_format=image_format,
        port=port,
        use_https=use_https,
        serverpart_start=sp_start,
        serverpart_end=sp_end,
        overlay_id_1=ov1,
        overlay_id_2=ov2,
        is_satellite=(image_format == FMT_JPG and not is_overlay),
        is_overlay=is_overlay,
        origin=origin,
    )


# ---------------------------------------------------------------------------
# Pure-Python ISO/IEC 18004 QR Code (Byte Mode, ECC Level L, Versions 1..20)
# Zero external dependencies — encodes directly to standard scannable PNG bytes.
# ---------------------------------------------------------------------------

# Version 1..20 table for ECC Level L:
# (total_codewords, ec_codewords_per_block, num_blocks_group1, data_cw_group1, num_blocks_group2, data_cw_group2)
_QR_VER_L: dict[int, tuple[int, int, int, int, int, int]] = {
    1: (26, 7, 1, 19, 0, 0),
    2: (44, 10, 1, 34, 0, 0),
    3: (70, 15, 1, 55, 0, 0),
    4: (100, 20, 1, 80, 0, 0),
    5: (134, 26, 1, 108, 0, 0),
    6: (172, 18, 2, 68, 0, 0),
    7: (196, 20, 2, 78, 0, 0),
    8: (242, 24, 2, 97, 0, 0),
    9: (292, 30, 2, 116, 0, 0),
    10: (346, 18, 2, 68, 2, 69),
    11: (404, 20, 4, 81, 0, 0),
    12: (466, 24, 2, 92, 2, 93),
    13: (532, 26, 4, 107, 0, 0),
    14: (581, 30, 3, 115, 1, 116),
    15: (655, 22, 5, 87, 1, 88),
    16: (733, 24, 5, 98, 1, 99),
    17: (815, 28, 1, 107, 5, 108),
    18: (901, 30, 5, 120, 1, 121),
    19: (991, 28, 3, 113, 4, 114),
    20: (1085, 28, 3, 107, 5, 108),
}

_ALIGN_POS: dict[int, list[int]] = {
    1: [],
    2: [6, 18],
    3: [6, 22],
    4: [6, 26],
    5: [6, 30],
    6: [6, 34],
    7: [6, 22, 38],
    8: [6, 24, 42],
    9: [6, 26, 46],
    10: [6, 28, 50],
    11: [6, 30, 54],
    12: [6, 32, 58],
    13: [6, 34, 62],
    14: [6, 26, 46, 66],
    15: [6, 26, 48, 70],
    16: [6, 26, 50, 74],
    17: [6, 30, 54, 78],
    18: [6, 30, 56, 82],
    19: [6, 30, 58, 86],
    20: [6, 34, 62, 90],
}

# Precomputed GF(256) tables with primitive polynomial 0x11D
_GF_EXP = [0] * 512
_GF_LOG = [0] * 256
_x = 1
for _i in range(255):
    _GF_EXP[_i] = _x
    _GF_LOG[_x] = _i
    _x <<= 1
    if _x & 0x100:
        _x ^= 0x11D
for _i in range(255, 512):
    _GF_EXP[_i] = _GF_EXP[_i - 255]


def _gf_mul(a: int, b: int) -> int:
    if a == 0 or b == 0:
        return 0
    return _GF_EXP[_GF_LOG[a] + _GF_LOG[b]]


def _rs_generator(degree: int) -> list[int]:
    poly = [1]
    for i in range(degree):
        root = _GF_EXP[i]
        nxt = [0] * (len(poly) + 1)
        for j, coef in enumerate(poly):
            nxt[j] ^= coef
            nxt[j + 1] ^= _gf_mul(coef, root)
        poly = nxt
    return poly


def _rs_remainder(data: list[int], ec_len: int) -> list[int]:
    gen = _rs_generator(ec_len)
    rem = list(data) + [0] * ec_len
    for i in range(len(data)):
        factor = rem[i]
        if factor != 0:
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], factor)
    return rem[len(data) :]


def _select_version(byte_len: int) -> int:
    for ver in range(1, 21):
        _tot, _ec, g1_n, g1_d, g2_n, g2_d = _QR_VER_L[ver]
        cap_bytes = g1_n * g1_d + g2_n * g2_d
        char_count_bits = 8 if ver <= 9 else 16
        needed_bits = 4 + char_count_bits + byte_len * 8
        if needed_bits <= cap_bytes * 8:
            return ver
    raise ValueError(f"Payload too long for QR versions 1..20 ({byte_len} bytes)")


def _encode_codewords(payload: bytes, ver: int) -> list[int]:
    _tot, ec_len, g1_n, g1_d, g2_n, g2_d = _QR_VER_L[ver]
    data_cap = g1_n * g1_d + g2_n * g2_d
    bits: list[int] = []

    def _append_bits(val: int, count: int) -> None:
        for shift in range(count - 1, -1, -1):
            bits.append((val >> shift) & 1)

    _append_bits(0b0100, 4)  # Byte mode indicator
    _append_bits(len(payload), 8 if ver <= 9 else 16)
    for b in payload:
        _append_bits(b, 8)

    # Terminator up to 4 zero bits
    term = min(4, data_cap * 8 - len(bits))
    _append_bits(0, term)
    # Pad to byte boundary
    while len(bits) % 8 != 0:
        bits.append(0)

    data_bytes: list[int] = []
    for i in range(0, len(bits), 8):
        byte_val = 0
        for j in range(8):
            byte_val = (byte_val << 1) | bits[i + j]
        data_bytes.append(byte_val)

    pad_cycle = (0xEC, 0x11)
    p_idx = 0
    while len(data_bytes) < data_cap:
        data_bytes.append(pad_cycle[p_idx & 1])
        p_idx += 1

    # Split into RS blocks and interleave
    blocks_data: list[list[int]] = []
    blocks_ec: list[list[int]] = []
    pos = 0
    for count, dlen in ((g1_n, g1_d), (g2_n, g2_d)):
        for _ in range(count):
            blk = data_bytes[pos : pos + dlen]
            pos += dlen
            blocks_data.append(blk)
            blocks_ec.append(_rs_remainder(blk, ec_len))

    out: list[int] = []
    max_d = max(len(b) for b in blocks_data)
    for i in range(max_d):
        for blk in blocks_data:
            if i < len(blk):
                out.append(blk[i])
    for i in range(ec_len):
        for ec in blocks_ec:
            out.append(ec[i])
    return out


def _format_bits(ecc_indicator: int, mask: int) -> int:
    data = (ecc_indicator << 3) | mask
    rem = data << 10
    for i in range(14, 9, -1):
        if rem & (1 << i):
            rem ^= 0x537 << (i - 10)
    return ((data << 10) | rem) ^ 0x5412


def _version_bits(ver: int) -> int:
    rem = ver << 12
    for i in range(17, 11, -1):
        if rem & (1 << i):
            rem ^= 0x1F25 << (i - 12)
    return (ver << 12) | rem


def make_qr_matrix(text: str, *, mask: int | None = None) -> list[list[bool]]:
    """Build a standard ISO/IEC 18004 QR code boolean matrix (True = dark module)."""
    payload = text.encode("utf-8")
    ver = _select_version(len(payload))
    size = ver * 4 + 17
    codewords = _encode_codewords(payload, ver)

    grid: list[list[bool]] = [[False] * size for _ in range(size)]
    is_func: list[list[bool]] = [[False] * size for _ in range(size)]

    def _set_func(r: int, c: int, val: bool) -> None:
        if 0 <= r < size and 0 <= c < size:
            grid[r][c] = val
            is_func[r][c] = True

    # 1. Finder patterns + separators
    for fr, fc in ((0, 0), (0, size - 7), (size - 7, 0)):
        for dr in range(-1, 8):
            for dc in range(-1, 8):
                r, c = fr + dr, fc + dc
                if 0 <= r < size and 0 <= c < size:
                    in_outer = 0 <= dr <= 6 and 0 <= dc <= 6
                    dark = in_outer and (
                        dr in (0, 6) or dc in (0, 6) or (2 <= dr <= 4 and 2 <= dc <= 4)
                    )
                    _set_func(r, c, dark)

    # 2. Timing patterns
    for i in range(8, size - 8):
        _set_func(6, i, i % 2 == 0)
        _set_func(i, 6, i % 2 == 0)

    # 3. Alignment patterns (skip only the 3 corners occupied by finder patterns)
    apos = _ALIGN_POS[ver]
    for ar in apos:
        for ac in apos:
            if (ar == 6 and ac == 6) or (ar == 6 and ac == apos[-1]) or (ar == apos[-1] and ac == 6):
                continue
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    dark = max(abs(dr), abs(dc)) != 1
                    _set_func(ar + dr, ac + dc, dark)

    # 4. Reserve format information + dark module
    for i in range(9):
        if i != 6:
            _set_func(8, i, False)
            _set_func(i, 8, False)
    for i in range(8):
        _set_func(8, size - 1 - i, False)
        _set_func(size - 1 - i, 8, False)
    _set_func(size - 8, 8, True)  # mandatory dark module

    # 5. Version info blocks (ver >= 7)
    if ver >= 7:
        vbits = _version_bits(ver)
        for i in range(18):
            bit = bool((vbits >> i) & 1)
            a, b = size - 11 + (i % 3), i // 3
            _set_func(a, b, bit)
            _set_func(b, a, bit)

    # 6. Place data + EC bits in zigzag columns
    bit_stream: list[bool] = []
    for cw in codewords:
        for shift in range(7, -1, -1):
            bit_stream.append(bool((cw >> shift) & 1))

    b_idx = 0
    upward = True
    col = size - 1
    while col > 0:
        if col == 6:
            col -= 1
        rows = range(size - 1, -1, -1) if upward else range(size)
        for r in rows:
            for dc in (0, -1):
                c = col + dc
                if not is_func[r][c]:
                    grid[r][c] = bit_stream[b_idx] if b_idx < len(bit_stream) else False
                    b_idx += 1
        upward = not upward
        col -= 2

    # 7. Evaluate all 8 mask patterns and select lowest penalty
    mask_fns = (
        lambda r, c: (r + c) % 2 == 0,
        lambda r, c: r % 2 == 0,
        lambda r, c: c % 3 == 0,
        lambda r, c: (r + c) % 3 == 0,
        lambda r, c: ((r // 2) + (c // 3)) % 2 == 0,
        lambda r, c: (r * c) % 2 + (r * c) % 3 == 0,
        lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
        lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0,
    )

    def _apply_format(mat: list[list[bool]], mask_id: int) -> None:
        # ECC Level L indicator = 0b01
        fbits = _format_bits(0b01, mask_id)
        for i in range(6):
            mat[8][i] = bool((fbits >> (14 - i)) & 1)
        mat[8][7] = bool((fbits >> 8) & 1)
        mat[8][8] = bool((fbits >> 7) & 1)
        mat[7][8] = bool((fbits >> 6) & 1)
        for i in range(6):
            mat[5 - i][8] = bool((fbits >> (5 - i)) & 1)
        for i in range(8):
            mat[8][size - 1 - i] = bool((fbits >> i) & 1)
        for i in range(7):
            mat[size - 1 - i][8] = bool((fbits >> (14 - i)) & 1)

    def _penalty(mat: list[list[bool]]) -> int:
        pen = 0
        # Rule 1: adjacent modules in row/col of same color
        for r in range(size):
            run = 1
            for c in range(1, size):
                if mat[r][c] == mat[r][c - 1]:
                    run += 1
                    if run == 5:
                        pen += 3
                    elif run > 5:
                        pen += 1
                else:
                    run = 1
        for c in range(size):
            run = 1
            for r in range(1, size):
                if mat[r][c] == mat[r - 1][c]:
                    run += 1
                    if run == 5:
                        pen += 3
                    elif run > 5:
                        pen += 1
                else:
                    run = 1
        # Rule 2: 2x2 blocks
        for r in range(size - 1):
            for c in range(size - 1):
                v = mat[r][c]
                if v == mat[r][c + 1] == mat[r + 1][c] == mat[r + 1][c + 1]:
                    pen += 3
        # Rule 4: dark ratio balance
        dark_cnt = sum(1 for row in mat for v in row if v)
        pct = dark_cnt * 100 // (size * size)
        pen += abs(pct - 50) // 5 * 10
        return pen

    best_mat: list[list[bool]] | None = None
    best_pen = 10**9
    if mask is not None and mask not in range(8):
        raise ValueError("QR mask must be between 0 and 7")
    for mid, fn in enumerate(mask_fns):
        if mask is not None and mid != mask:
            continue
        cand = [
            [grid[r][c] ^ (not is_func[r][c] and fn(r, c)) for c in range(size)]
            for r in range(size)
        ]
        _apply_format(cand, mid)
        p = _penalty(cand)
        if p < best_pen:
            best_pen = p
            best_mat = cand

    assert best_mat is not None
    return best_mat


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    crc = zlib.crc32(tag + data) & 0xFFFFFFFF
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)


from functools import lru_cache


@lru_cache(maxsize=256)
def render_qr_png(text: str, scale: int = 8, border: int = 4, *, mask: int | None = None) -> bytes:
    """Render an ISO/IEC 18004 QR code as a compact 1-bit monochrome PNG (~6x smaller than 8-bit)."""
    mat = make_qr_matrix(text, mask=mask)
    n = len(mat)
    dim = (n + border * 2) * scale
    row_bytes_len = (dim + 7) // 8

    # 1-bit grayscale PNG: 1=white, 0=black (MSB first)
    white_row = b"\x00" + (b"\xff" * row_bytes_len)
    rows: list[bytes] = [white_row] * (border * scale)

    if scale == 8:
        # Fast path: each QR module maps to 1 exact byte (0x00 dark, 0xFF white)
        margin = b"\xff" * border
        for r in range(n):
            line = bytearray(b"\x00")
            line.extend(margin)
            line.extend(0x00 if dark else 0xFF for dark in mat[r])
            line.extend(margin)
            row_b = bytes(line)
            rows.extend([row_b] * 8)
    else:
        for r in range(n):
            buf = bytearray(b"\x00" + (b"\xff" * row_bytes_len))
            for c, dark in enumerate(mat[r]):
                if not dark:
                    continue
                x0 = (border + c) * scale
                for x in range(x0, x0 + scale):
                    buf[1 + (x >> 3)] &= ~(0x80 >> (x & 7))
            row_b = bytes(buf)
            rows.extend([row_b] * scale)

    rows.extend([white_row] * (border * scale))

    raw_img = b"".join(rows)
    ihdr = struct.pack(">IIBBBBB", dim, dim, 1, 0, 0, 0, 0)  # 1-bit monochrome grayscale
    idat = zlib.compress(raw_img, level=9)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", ihdr)
        + _png_chunk(b"IDAT", idat)
        + _png_chunk(b"IEND", b"")
    )


def write_ovobj_qr_png(path: Path, src: MapSource, scale: int = 8, border: int = 4, *, mask: int | None = None) -> str:
    """Write a scannable OvitalMap QR PNG for `src` and return the encoded `ovobj?t=37` payload."""
    payload = encode_ovobj_qr(src)
    png_bytes = render_qr_png(payload, scale=scale, border=border, mask=mask)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != png_bytes:
        path.write_bytes(png_bytes)
    return payload
