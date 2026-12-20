"""Stdlib raster inspection for blank / placeholder map tiles.

PNG is decoded with zlib. Baseline JPEG (SOF0) is decoded with a compact
integer IDCT path. No third-party imaging library is required.
"""

from __future__ import annotations

import struct
import zlib

# JPEG zig-zag order
_ZIGZAG = (
    0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5,
    12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28,
    35, 42, 49, 56, 57, 50, 43, 36, 29, 22, 15, 23, 30, 37, 44, 51,
    58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63,
)

_IDCT_SCALE = (
    0.3535533905932738,
    0.4903926402016152,
    0.4619397662556434,
    0.4157348061512726,
    0.3535533905932738,
    0.2777851165098011,
    0.1913417161825449,
    0.0975451610080642,
)


def classify_blank_tile(payload: bytes) -> str:
    """Return 'transparent', 'white', 'black', or '' if the tile has real content.

    Undecodable payloads return '' so a live source is not dropped solely because
    this inspector cannot parse an unusual but valid image.
    """
    pixels = decode_rgba_pixels(payload)
    if not pixels:
        return ""
    n = len(pixels)
    transparent = white = black = 0
    for r, g, b, a in pixels:
        if a <= 8:
            transparent += 1
            continue
        if r >= 250 and g >= 250 and b >= 250:
            white += 1
        elif r <= 5 and g <= 5 and b <= 5:
            black += 1
    # Fully blank: every pixel is transparent, or every opaque pixel is white/black.
    if transparent == n:
        return "transparent"
    if white + transparent == n and white > 0:
        return "white"
    if black + transparent == n and black > 0:
        return "black"
    return ""


def decode_rgba_pixels(payload: bytes) -> list[tuple[int, int, int, int]] | None:
    if payload.startswith(b"\x89PNG\r\n\x1a\n"):
        return _decode_png_rgba(payload)
    if payload.startswith(b"\xff\xd8\xff"):
        return _decode_jpeg_rgba(payload)
    return None


def _decode_png_rgba(data: bytes) -> list[tuple[int, int, int, int]] | None:
    try:
        pos = 8
        width = height = bit_depth = color_type = interlace = None
        palette: list[tuple[int, int, int]] = []
        trns = b""
        idat = bytearray()
        while pos + 8 <= len(data):
            length = struct.unpack(">I", data[pos : pos + 4])[0]
            ctype = data[pos + 4 : pos + 8]
            chunk = data[pos + 8 : pos + 8 + length]
            pos += 12 + length
            if ctype == b"IHDR" and length >= 13:
                width, height, bit_depth, color_type, _comp, _filt, interlace = struct.unpack(
                    ">IIBBBBB", chunk[:13]
                )
            elif ctype == b"PLTE":
                palette = [
                    (chunk[i], chunk[i + 1], chunk[i + 2])
                    for i in range(0, len(chunk) - 2, 3)
                ]
            elif ctype == b"tRNS":
                trns = chunk
            elif ctype == b"IDAT":
                idat.extend(chunk)
            elif ctype == b"IEND":
                break
        if not width or not height or bit_depth is None or color_type is None:
            return None
        raw = zlib.decompress(bytes(idat))
        samples = _png_unfilter_and_unpack(
            raw, width, height, bit_depth, color_type, interlace or 0
        )
        if samples is None:
            return None
        return _png_samples_to_rgba(samples, color_type, palette, trns)
    except Exception:
        return None


def _png_bpp(color_type: int, bit_depth: int) -> int:
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    bits = channels * bit_depth
    return max(1, (bits + 7) // 8)


def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def _unfilter_scanlines(raw: bytes, width: int, height: int, bpp: int, stride: int) -> bytes | None:
    expected = height * (1 + stride)
    if len(raw) < expected:
        return None
    out = bytearray(height * stride)
    prev = bytearray(stride)
    src = 0
    for row in range(height):
        ftype = raw[src]
        src += 1
        cur = bytearray(raw[src : src + stride])
        src += stride
        if ftype == 1:
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + left) & 255
        elif ftype == 2:
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 255
        elif ftype == 3:
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + prev[i]) // 2)) & 255
        elif ftype == 4:
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                up = prev[i]
                ul = prev[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + _paeth(left, up, ul)) & 255
        elif ftype != 0:
            return None
        out[row * stride : (row + 1) * stride] = cur
        prev = cur
    return bytes(out)


def _unpack_scanlines(
    recon: bytes, width: int, height: int, bit_depth: int, color_type: int
) -> list[tuple[int, ...]] | None:
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    stride = (width * channels * bit_depth + 7) // 8
    pixels: list[tuple[int, ...]] = []
    for row in range(height):
        line = recon[row * stride : (row + 1) * stride]
        if bit_depth == 8:
            for x in range(width):
                off = x * channels
                pixels.append(tuple(line[off : off + channels]))
        elif bit_depth == 16:
            for x in range(width):
                vals = []
                off = x * channels * 2
                for c in range(channels):
                    vals.append(line[off + c * 2])  # high byte is enough for blank checks
                pixels.append(tuple(vals))
        elif bit_depth in (1, 2, 4):
            mask = (1 << bit_depth) - 1
            bitpos = 0
            for _x in range(width):
                vals = []
                for _c in range(channels):
                    byte = line[bitpos // 8]
                    shift = 8 - bit_depth - (bitpos % 8)
                    vals.append((byte >> shift) & mask)
                    bitpos += bit_depth
                pixels.append(tuple(vals))
        else:
            return None
    return pixels


def _png_unfilter_and_unpack(
    raw: bytes,
    width: int,
    height: int,
    bit_depth: int,
    color_type: int,
    interlace: int,
) -> list[tuple[int, ...]] | None:
    if color_type not in (0, 2, 3, 4, 6):
        return None
    bpp = _png_bpp(color_type, bit_depth)
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[color_type]
    if interlace == 0:
        stride = (width * channels * bit_depth + 7) // 8
        recon = _unfilter_scanlines(raw, width, height, bpp, stride)
        if recon is None:
            return None
        return _unpack_scanlines(recon, width, height, bit_depth, color_type)
    if interlace != 1:
        return None
    canvas: list[tuple[int, ...] | None] = [None] * (width * height)
    offset = 0
    table = (
        (0, 0, 8, 8),
        (4, 0, 8, 8),
        (0, 4, 4, 8),
        (2, 0, 4, 4),
        (0, 2, 2, 4),
        (1, 0, 2, 2),
        (0, 1, 1, 2),
    )
    for x0, y0, xs, ys in table:
        pw = 0 if width <= x0 else (width - x0 + xs - 1) // xs
        ph = 0 if height <= y0 else (height - y0 + ys - 1) // ys
        if pw == 0 or ph == 0:
            continue
        stride = (pw * channels * bit_depth + 7) // 8
        block = raw[offset : offset + ph * (1 + stride)]
        offset += ph * (1 + stride)
        recon = _unfilter_scanlines(block, pw, ph, bpp, stride)
        if recon is None:
            return None
        pass_pixels = _unpack_scanlines(recon, pw, ph, bit_depth, color_type)
        if pass_pixels is None:
            return None
        i = 0
        for yy in range(ph):
            for xx in range(pw):
                canvas[(y0 + yy * ys) * width + (x0 + xx * xs)] = pass_pixels[i]
                i += 1
    if any(p is None for p in canvas):
        return None
    return [p for p in canvas if p is not None]


def _png_samples_to_rgba(
    samples: list[tuple[int, ...]],
    color_type: int,
    palette: list[tuple[int, int, int]],
    trns: bytes,
) -> list[tuple[int, int, int, int]]:
    out: list[tuple[int, int, int, int]] = []
    if color_type == 0:
        key = struct.unpack(">H", trns[:2])[0] if len(trns) >= 2 else None
        for (g,) in samples:
            a = 0 if key is not None and g == key else 255
            out.append((g, g, g, a))
    elif color_type == 2:
        key = struct.unpack(">HHH", trns[:6]) if len(trns) >= 6 else None
        for r, g, b in samples:
            a = 0 if key is not None and (r, g, b) == key else 255
            out.append((r, g, b, a))
    elif color_type == 3:
        for (idx,) in samples:
            if idx < len(palette):
                r, g, b = palette[idx]
            else:
                r = g = b = 0
            a = trns[idx] if idx < len(trns) else 255
            out.append((r, g, b, a))
    elif color_type == 4:
        for g, a in samples:
            out.append((g, g, g, a))
    else:
        for r, g, b, a in samples:
            out.append((r, g, b, a))
    return out


class _BitReader:
    def __init__(self, data: bytes) -> None:
        self.data = data
        self.pos = 0
        self.bits = 0
        self.nbits = 0

    def _fill(self) -> None:
        while self.nbits <= 24 and self.pos < len(self.data):
            b = self.data[self.pos]
            self.pos += 1
            if b == 0xFF:
                if self.pos < len(self.data) and self.data[self.pos] == 0x00:
                    self.pos += 1
                else:
                    # Marker encountered; stop filling so SOS payload ends cleanly.
                    self.pos -= 1
                    break
            self.bits = (self.bits << 8) | b
            self.nbits += 8

    def get(self, n: int) -> int:
        if n == 0:
            return 0
        self._fill()
        if self.nbits < n:
            raise ValueError("truncated jpeg entropy")
        self.nbits -= n
        return (self.bits >> self.nbits) & ((1 << n) - 1)

    def receive_extend(self, n: int) -> int:
        if n == 0:
            return 0
        v = self.get(n)
        if v < (1 << (n - 1)):
            v += (-1 << n) + 1
        return v


def _build_huffman(bits: list[int], values: list[int]) -> dict[tuple[int, int], int]:
    table: dict[tuple[int, int], int] = {}
    code = 0
    k = 0
    for length in range(1, 17):
        for _ in range(bits[length - 1]):
            table[(length, code)] = values[k]
            k += 1
            code += 1
        code <<= 1
    return table


def _huff_decode(reader: _BitReader, table: dict[tuple[int, int], int]) -> int:
    code = 0
    for length in range(1, 17):
        code = (code << 1) | reader.get(1)
        key = (length, code)
        if key in table:
            return table[key]
    raise ValueError("bad huffman code")


def _idct_block(block: list[float]) -> list[int]:
    # Separable float IDCT is accurate enough for blank/solid detection.
    tmp = [0.0] * 64
    for y in range(8):
        for x in range(8):
            s = 0.0
            for u in range(8):
                s += _IDCT_SCALE[u] * block[y * 8 + u] * _COS[u][x]
            tmp[y * 8 + x] = s
    out = [0] * 64
    for x in range(8):
        for y in range(8):
            s = 0.0
            for v in range(8):
                s += _IDCT_SCALE[v] * tmp[v * 8 + x] * _COS[v][y]
            val = int(round(s + 128.0))
            out[y * 8 + x] = 0 if val < 0 else (255 if val > 255 else val)
    return out


def _init_cos() -> list[list[float]]:
    import math

    table = [[0.0] * 8 for _ in range(8)]
    for u in range(8):
        for x in range(8):
            table[u][x] = math.cos(((2 * x + 1) * u * math.pi) / 16.0)
    return table


_COS = _init_cos()


def _decode_jpeg_rgba(data: bytes) -> list[tuple[int, int, int, int]] | None:
    try:
        return _decode_jpeg_rgba_inner(data)
    except Exception:
        return None


def _decode_jpeg_rgba_inner(data: bytes) -> list[tuple[int, int, int, int]] | None:
    pos = 2
    qtables: dict[int, list[int]] = {}
    huff_dc: dict[int, dict[tuple[int, int], int]] = {}
    huff_ac: dict[int, dict[tuple[int, int], int]] = {}
    width = height = 0
    comps: list[dict[str, int]] = []
    sos = None
    entropy = b""
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            pos += 1
            continue
        while pos < len(data) and data[pos] == 0xFF:
            pos += 1
        if pos >= len(data):
            break
        marker = data[pos]
        pos += 1
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue
        if pos + 2 > len(data):
            break
        seglen = struct.unpack(">H", data[pos : pos + 2])[0]
        payload = data[pos + 2 : pos + seglen]
        pos += seglen
        if marker == 0xDB:  # DQT
            i = 0
            while i < len(payload):
                info = payload[i]
                i += 1
                tq = info & 0x0F
                pq = info >> 4
                table = []
                if pq == 0:
                    table = list(payload[i : i + 64])
                    i += 64
                else:
                    for _ in range(64):
                        table.append(struct.unpack(">H", payload[i : i + 2])[0])
                        i += 2
                qtables[tq] = table
        elif marker == 0xC4:  # DHT
            i = 0
            while i < len(payload):
                info = payload[i]
                i += 1
                tc, th = info >> 4, info & 0x0F
                bits = list(payload[i : i + 16])
                i += 16
                n = sum(bits)
                values = list(payload[i : i + n])
                i += n
                table = _build_huffman(bits, values)
                if tc == 0:
                    huff_dc[th] = table
                else:
                    huff_ac[th] = table
        elif marker == 0xC0:  # SOF0 baseline
            height, width = struct.unpack(">HH", payload[1:5])
            ncomp = payload[5]
            comps = []
            i = 6
            for _ in range(ncomp):
                cid, samp, tq = payload[i], payload[i + 1], payload[i + 2]
                comps.append({"id": cid, "h": samp >> 4, "v": samp & 0x0F, "tq": tq, "td": 0, "ta": 0})
                i += 3
        elif marker == 0xC2:
            return None  # progressive JPEG not required for current tile set
        elif marker == 0xDA:  # SOS
            ns = payload[0]
            i = 1
            id_to_comp = {c["id"]: c for c in comps}
            scan_ids = []
            for _ in range(ns):
                cid = payload[i]
                td_ta = payload[i + 1]
                i += 2
                comp = id_to_comp[cid]
                comp["td"] = td_ta >> 4
                comp["ta"] = td_ta & 0x0F
                scan_ids.append(cid)
            sos = scan_ids
            entropy = data[pos:]
            break
    if not width or not height or not comps or sos is None:
        return None

    max_h = max(c["h"] for c in comps)
    max_v = max(c["v"] for c in comps)
    mcu_w = 8 * max_h
    mcu_h = 8 * max_v
    mcus_x = (width + mcu_w - 1) // mcu_w
    mcus_y = (height + mcu_h - 1) // mcu_h

    planes = {
        c["id"]: [0] * (((width * c["h"] + max_h - 1) // max_h) * ((height * c["v"] + max_v - 1) // max_v))
        for c in comps
    }
    plane_w = {
        c["id"]: (width * c["h"] + max_h - 1) // max_h
        for c in comps
    }

    reader = _BitReader(entropy)
    preds = {c["id"]: 0 for c in comps}
    for my in range(mcus_y):
        for mx in range(mcus_x):
            for cid in sos:
                comp = next(c for c in comps if c["id"] == cid)
                qt = qtables[comp["tq"]]
                dc_table = huff_dc[comp["td"]]
                ac_table = huff_ac[comp["ta"]]
                for vy in range(comp["v"]):
                    for hx in range(comp["h"]):
                        block = [0.0] * 64
                        dc_len = _huff_decode(reader, dc_table)
                        diff = reader.receive_extend(dc_len)
                        preds[cid] += diff
                        block[0] = float(preds[cid] * qt[0])
                        k = 1
                        while k < 64:
                            rs = _huff_decode(reader, ac_table)
                            r, s = rs >> 4, rs & 0x0F
                            if s == 0:
                                if r == 0:
                                    break
                                if r == 15:
                                    k += 16
                                    continue
                                break
                            k += r
                            if k >= 64:
                                break
                            ac = reader.receive_extend(s)
                            block[_ZIGZAG[k]] = float(ac * qt[k])
                            k += 1
                        spatial = _idct_block(block)
                        # Write block into component plane
                        pw = plane_w[cid]
                        x0 = (mx * comp["h"] + hx) * 8
                        y0 = (my * comp["v"] + vy) * 8
                        ph = (height * comp["v"] + max_v - 1) // max_v
                        for yy in range(8):
                            py = y0 + yy
                            if py >= ph:
                                continue
                            for xx in range(8):
                                px = x0 + xx
                                if px >= pw:
                                    continue
                                planes[cid][py * pw + px] = spatial[yy * 8 + xx]

    # Convert to RGB
    pixels: list[tuple[int, int, int, int]] = []
    if len(comps) == 1:
        cid = comps[0]["id"]
        pw = plane_w[cid]
        plane = planes[cid]
        for y in range(height):
            for x in range(width):
                g = plane[y * pw + x]
                pixels.append((g, g, g, 255))
        return pixels

    # Assume YCbCr 3-component
    y_c, cb_c, cr_c = comps[0], comps[1], comps[2]
    y_pw, cb_pw, cr_pw = plane_w[y_c["id"]], plane_w[cb_c["id"]], plane_w[cr_c["id"]]
    y_plane, cb_plane, cr_plane = planes[y_c["id"]], planes[cb_c["id"]], planes[cr_c["id"]]
    for y in range(height):
        for x in range(width):
            Y = y_plane[y * y_pw + x]
            cbx = x * cb_c["h"] // max_h
            cby = y * cb_c["v"] // max_v
            crx = x * cr_c["h"] // max_h
            cry = y * cr_c["v"] // max_v
            Cb = cb_plane[cby * cb_pw + cbx] - 128
            Cr = cr_plane[cry * cr_pw + crx] - 128
            r = int(round(Y + 1.402 * Cr))
            g = int(round(Y - 0.344136 * Cb - 0.714136 * Cr))
            b = int(round(Y + 1.772 * Cb))
            pixels.append(
                (
                    0 if r < 0 else (255 if r > 255 else r),
                    0 if g < 0 else (255 if g > 255 else g),
                    0 if b < 0 else (255 if b > 255 else b),
                    255,
                )
            )
    return pixels
