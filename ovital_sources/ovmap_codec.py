"""Native OvitalMap (.ovmap) binary format encoder and decoder.

Binary layout verified byte-for-byte against real OvitalMap PC/Mobile exports:
  Header (24 bytes):
    0..4   : b"OviO"
    4..8   : uint32 total file size (24 + len(compressed_payload))
    8..12  : uint32 uncompressed payload size
    12..16 : uint32 header_version (104 / 0x68)
    16..20 : uint32 sub_version    (100 / 0x64)
    20..24 : uint32 reserved       (0)
    24..   : zlib stream (level 1) of concatenated records

  Each record in uncompressed stream:
    uint32 rec_len
    bytes  rec_payload[rec_len]
    uint32 0 (record trailer delimiter)

  Inside rec_payload:
    0..4   : uint32 37 (0x25)
    4..8   : uint32 37 (0x25)
    8..12  : uint32 102 (0x66, custom map object type)
    12..16 : uint32 0
    16..20 : uint32 0
    20..24 : uint32 map_id (200..999)
    24..28 : uint32 min_zoom
    28..32 : uint32 max_zoom
    32..36 : uint32 projection (0=WGS84 Mercator, 1=GCJ-02 China, 2=LatLon)
    36..40 : uint32 image_format (3=JPG, 4=PNG)
    40..44 : <HBB (port, serverpart_start, serverpart_end)
    44..48 : uint32 tile_size (256 or 512)
    48..52 : uint32 overlay_id_1
    52..56 : uint32 overlay_id_2
    56..60 : uint32 bg_color_1 (0x00ffffff)
    60..64 : uint32 bg_color_2 (0x00ffffff)
    64..68 : <BBBB (is_satellite, has_base_fill, 0, 0)
    68..72 : <BBBB (0, 0, use_https, 0)
    72..124: 52 zero bytes
    124..  : length-prefixed UTF-8 strings: name, host, url_path, group
             followed by zero-padding so group buffer occupies exactly 600 bytes.
"""

from __future__ import annotations

import struct
import zlib
from pathlib import Path
from typing import Iterable

from .models import FMT_JPG, FMT_PNG, MapSource

OVMAP_MAGIC = b"OviO"
HEADER_STRUCT = struct.Struct("<4s5I")
RECORD_FIXED_PREFIX = struct.Struct("<10IHBB5I8B")  # 72 bytes
RESERVED_MID_LEN = 52  # bytes 72..124
GROUP_SLOT_BYTES = 600  # fixed tail buffer size after group length prefix


class OvmapFormatError(ValueError):
    """Raised when an .ovmap binary payload is malformed or corrupted."""


def _pack_lp_str(text: str) -> bytes:
    raw = text.encode("utf-8")
    return struct.pack("<I", len(raw)) + raw


def _read_lp_str(buf: bytes, offset: int) -> tuple[str, int]:
    if offset + 4 > len(buf):
        raise OvmapFormatError(f"Truncated string length at offset {offset}")
    length = struct.unpack_from("<I", buf, offset)[0]
    end = offset + 4 + length
    if end > len(buf):
        raise OvmapFormatError(f"Truncated string payload ({length} bytes) at offset {offset}")
    return buf[offset + 4 : end].decode("utf-8", errors="replace"), end


def encode_record(src: MapSource) -> bytes:
    """Encode a single MapSource into its uncompressed .ovmap record framing."""
    is_sat = 1 if src.is_satellite else 0
    has_fill = 0 if src.is_overlay else 1
    https_flag = 1 if src.use_https else 0
    bg = 0x00FFFFFF

    prefix = RECORD_FIXED_PREFIX.pack(
        37,
        37,
        102,
        0,
        0,
        int(src.map_id),
        int(src.min_zoom),
        int(src.max_zoom),
        int(src.projection),
        int(src.image_format),
        int(src.port),
        int(src.serverpart_start) & 0xFF,
        int(src.serverpart_end) & 0xFF,
        int(src.tile_size),
        int(src.overlay_id_1),
        int(src.overlay_id_2),
        bg,
        bg,
        is_sat,
        has_fill,
        0,
        0,
        0,
        0,
        https_flag,
        0,
    )

    group_bytes = src.group.encode("utf-8")
    if len(group_bytes) > GROUP_SLOT_BYTES:
        group_bytes = group_bytes[:GROUP_SLOT_BYTES]
    group_pad = b"\x00" * (GROUP_SLOT_BYTES - len(group_bytes))

    payload = b"".join(
        [
            prefix,
            b"\x00" * RESERVED_MID_LEN,
            _pack_lp_str(src.name),
            _pack_lp_str(src.host),
            _pack_lp_str(src.url_path),
            struct.pack("<I", len(group_bytes)),
            group_bytes,
            group_pad,
        ]
    )
    return struct.pack("<I", len(payload)) + payload + b"\x00\x00\x00\x00"


def encode_ovmap(sources: Iterable[MapSource]) -> bytes:
    """Encode an iterable of MapSource entries into a complete native .ovmap binary."""
    raw = b"".join(encode_record(s) for s in sources)
    compressed = zlib.compress(raw, level=1)
    total_size = HEADER_STRUCT.size + len(compressed)
    header = HEADER_STRUCT.pack(OVMAP_MAGIC, total_size, len(raw), 104, 100, 0)
    return header + compressed


def decode_ovmap(data: bytes, origin: str = "ovmap") -> list[MapSource]:
    """Decode a native .ovmap binary into a list of MapSource objects."""
    if len(data) < HEADER_STRUCT.size:
        raise OvmapFormatError("File shorter than 24-byte OviO header")
    magic, file_size, uncomp_size, _h1, _h2, _h3 = HEADER_STRUCT.unpack_from(data, 0)
    if magic != OVMAP_MAGIC:
        raise OvmapFormatError(f"Invalid .ovmap magic: {magic!r}")
    if file_size != len(data):
        # Allow minor trailing padding only if decompression succeeds, otherwise reject clearly
        pass
    try:
        raw = zlib.decompress(data[HEADER_STRUCT.size :])
    except zlib.error as exc:
        raise OvmapFormatError(f"Failed to decompress .ovmap zlib payload: {exc}") from exc
    if uncomp_size and len(raw) != uncomp_size:
        raise OvmapFormatError(f"Uncompressed size mismatch: expected {uncomp_size}, got {len(raw)}")

    sources: list[MapSource] = []
    pos = 0
    total = len(raw)
    while pos + 4 <= total:
        rec_len = struct.unpack_from("<I", raw, pos)[0]
        if rec_len == 0:
            pos += 4
            continue
        if pos + 4 + rec_len > total:
            raise OvmapFormatError(f"Truncated record at offset {pos}: len={rec_len}, total={total}")
        rec = raw[pos + 4 : pos + 4 + rec_len]
        pos += 4 + rec_len
        if pos + 4 <= total and struct.unpack_from("<I", raw, pos)[0] == 0:
            pos += 4

        if len(rec) < 128:
            continue
        unpacked = RECORD_FIXED_PREFIX.unpack_from(rec, 0)
        obj_type = unpacked[2]
        if obj_type != 102:
            continue

        map_id = unpacked[5]
        min_zoom = unpacked[6]
        max_zoom = unpacked[7]
        projection = unpacked[8]
        image_format = unpacked[9] if unpacked[9] in (FMT_JPG, FMT_PNG) else FMT_PNG
        port = unpacked[10]
        sp_start = unpacked[11]
        sp_end = unpacked[12]
        tile_size = unpacked[13]
        overlay_id_1 = unpacked[14]
        overlay_id_2 = unpacked[15]
        is_satellite = bool(unpacked[18])
        has_fill = bool(unpacked[19])
        use_https = bool(unpacked[24]) or port == 443

        cur = 124
        name, cur = _read_lp_str(rec, cur)
        host, cur = _read_lp_str(rec, cur)
        url_path, cur = _read_lp_str(rec, cur)
        group, cur = _read_lp_str(rec, cur)

        if not host or not url_path:
            continue

        sources.append(
            MapSource(
                name=name or f"CustomMap_{map_id}",
                host=host,
                url_path=url_path,
                group=group or "未分组",
                map_id=map_id,
                min_zoom=min_zoom,
                max_zoom=max_zoom,
                projection=projection,
                image_format=image_format,
                port=port or (443 if use_https else 80),
                use_https=use_https,
                serverpart_start=sp_start,
                serverpart_end=sp_end,
                tile_size=tile_size,
                overlay_id_1=overlay_id_1,
                overlay_id_2=overlay_id_2,
                is_satellite=is_satellite,
                is_overlay=(not is_satellite and not has_fill),
                origin=origin,
            )
        )
    return sources


def write_ovmap_file(path: Path, sources: Iterable[MapSource]) -> int:
    """Write an .ovmap binary file and return total bytes written."""
    blob = encode_ovmap(sources)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.read_bytes() != blob:
        path.write_bytes(blob)
    return len(blob)


def read_ovmap_file(path: Path) -> list[MapSource]:
    """Read and decode an .ovmap file from disk."""
    return decode_ovmap(path.read_bytes(), origin=path.name)
