"""Canonical data models and explicit invariants for OvitalMap custom map sources."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

# Projection enum matching OvitalMap's native .ovmap binary encoding.
PROJ_WEBMERCATOR_GLOBAL = 0  # WGS84 / EPSG:3857 (Google, Esri, Bing, OSM)
PROJ_WEBMERCATOR_CHINA = 1   # GCJ-02 / Mars Web Mercator (Amap, Tencent)
PROJ_LATLON = 2              # Equirectangular / EPSG:4326 / CGCS2000 (Tianditu _c)

PROJECTION_NAMES: dict[int, str] = {
    PROJ_WEBMERCATOR_GLOBAL: "WGS84 (WebMercator)",
    PROJ_WEBMERCATOR_CHINA: "GCJ-02 (火星墨卡托)",
    PROJ_LATLON: "CGCS2000/WGS84 (经纬度)",
}

# Image format enum matching OvitalMap's native .ovmap binary encoding.
FMT_JPG = 3
FMT_PNG = 4

FORMAT_NAMES: dict[int, str] = {
    FMT_JPG: "jpg",
    FMT_PNG: "png",
}

MIN_CUSTOM_MAP_ID = 200
MAX_CUSTOM_MAP_ID = 999


@dataclass(slots=True)
class MapSource:
    """Canonical representation of an OvitalMap custom tile source."""

    name: str
    host: str
    url_path: str
    group: str = "综合图源"
    category: str = "vector-street"
    map_id: int = 0
    min_zoom: int = 1
    max_zoom: int = 18
    projection: int = PROJ_WEBMERCATOR_GLOBAL
    image_format: int = FMT_PNG
    port: int = 443
    use_https: bool = True
    serverpart_start: int = 0
    serverpart_end: int = 0
    tile_size: int = 256
    overlay_id_1: int = 0
    overlay_id_2: int = 0
    is_satellite: bool = False
    is_overlay: bool = False
    origin: str = "curated"
    region: str = "global"  # global | china | asia-pacific | europe | us | regional
    network_route: str = "overseas"  # china-direct | overseas
    curated_rank: int = 999  # lower = higher priority in curated top pack
    requires_key: bool = False
    notes: str = ""
    referer: str = ""
    # Live verification metadata (populated by prober)
    alive: bool = False
    latency_ms: int | None = None
    http_status: int | None = None
    detected_mime: str = ""
    tile_bytes: int = 0
    probe_error: str = ""
    endpoint_check: dict | None = field(default=None, repr=False, compare=False)
    daily_check: dict | None = field(default=None, repr=False, compare=False)
    tested_url: str = ""
    verified_at: str = ""

    def __post_init__(self) -> None:
        self.name = self.name.strip()
        self.host = self.host.strip()
        self.url_path = self.url_path.strip()
        if self.url_path and not self.url_path.startswith("/"):
            self.url_path = "/" + self.url_path
        self.min_zoom = max(0, min(int(self.min_zoom), 24))
        self.max_zoom = max(self.min_zoom, min(int(self.max_zoom), 24))
        if self.projection not in PROJECTION_NAMES:
            self.projection = PROJ_WEBMERCATOR_GLOBAL
        if self.image_format not in FORMAT_NAMES:
            self.image_format = FMT_PNG
        if self.port <= 0 or self.port > 65535:
            self.port = 443 if self.use_https else 80
        if self.tile_size not in (256, 512):
            self.tile_size = 256
        self.serverpart_start = max(0, min(int(self.serverpart_start), 255))
        self.serverpart_end = max(0, min(int(self.serverpart_end), 255))
        if self.serverpart_end < self.serverpart_start or (self.serverpart_end - self.serverpart_start) > 32:
            self.serverpart_start = 0
            self.serverpart_end = 0

    @property
    def scheme(self) -> str:
        return "https" if self.use_https else "http"

    @property
    def serverparts(self) -> list[str]:
        """Expand Ovital serverpart start/end bytes into concrete subdomain tokens."""
        if self.serverpart_end == 0:
            return []
        if self.serverpart_start >= 0x41 and self.serverpart_end >= self.serverpart_start:
            return [chr(c) for c in range(self.serverpart_start, self.serverpart_end + 1)]
        if self.serverpart_end >= self.serverpart_start:
            return [str(i) for i in range(self.serverpart_start, self.serverpart_end + 1)]
        return []

    @property
    def serverpart_spec(self) -> str:
        parts = self.serverparts
        if not parts:
            return ""
        return f"{parts[0]}-{parts[-1]}"

    @property
    def full_ovital_url(self) -> str:
        default_port = 443 if self.use_https else 80
        host_port = self.host if self.port == default_port else f"{self.host}:{self.port}"
        return f"{self.scheme}://{host_port}{self.url_path}"

    @property
    def standard_xyz_url(self) -> str:
        """Best-effort standard {x}/{y}/{z} URL for QGIS / Leaflet / LSV consumers."""
        url = self.full_ovital_url
        parts = self.serverparts
        if "{$serverpart}" in url and parts:
            url = url.replace("{$serverpart}", parts[0])
        return (
            url.replace("{$x}{$y}{$z}{4}", "{q}")
            .replace("{$x}", "{x}")
            .replace("{$y}", "{y}")
            .replace("{$y!}", "{-y}")
            .replace("{$z}", "{z}")
        )

    def to_subscription_dict(self) -> dict[str, Any]:
        """Serialize to clean public subscription JSON entry."""
        from .overlay_binder import is_transparent_road_overlay
        from .qr_codec import encode_ovobj_qr

        return {
            "map_id": self.map_id,
            "name": self.name,
            "group": self.group,
            "category": self.category,
            "region": self.region,
            "network_route": self.network_route,
            "scheme": self.scheme,
            "host": self.host,
            "port": self.port,
            "url_path": self.url_path,
            "ovital_url": self.full_ovital_url,
            "ovobj_qr": encode_ovobj_qr(self),
            "xyz_url": self.standard_xyz_url,
            "serverpart": self.serverpart_spec,
            "projection": PROJECTION_NAMES[self.projection],
            "projection_code": self.projection,
            "format": FORMAT_NAMES[self.image_format],
            "tile_size": self.tile_size,
            "min_zoom": self.min_zoom,
            "max_zoom": self.max_zoom,
            "overlay_id_1": self.overlay_id_1,
            "overlay_id_2": self.overlay_id_2,
            "is_satellite": self.is_satellite,
            "is_overlay": self.is_overlay,
            "is_road_overlay": is_transparent_road_overlay(self),
            "requires_key": self.requires_key,
            "origin": self.origin,
            "notes": self.notes,
            "health": {
                "alive": self.alive,
                "latency_ms": (None if self.latency_ms is None else int(round(self.latency_ms / 50.0) * 50)),
                "http_status": self.http_status,
                "mime": self.detected_mime,
                "tile_bytes": self.tile_bytes,
                "verified_at": self.verified_at,
            },
        }


@dataclass(slots=True)
class ProbeResult:
    """Result of a single live tile verification probe."""

    alive: bool
    latency_ms: int | None = None
    http_status: int | None = None
    detected_mime: str = ""
    tile_bytes: int = 0
    error: str = ""
    tested_url: str = ""
    verified_at: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def parse_serverpart_range(spec: str | list[str] | tuple[int, int] | None) -> tuple[int, int]:
    """Convert a serverpart specification ('0-3', 'a-c', ['a','b','c'], etc.) to Ovital byte pair."""
    if not spec:
        return (0, 0)
    if isinstance(spec, tuple) and len(spec) == 2:
        return (int(spec[0]), int(spec[1]))
    if isinstance(spec, list):
        items = [str(x).strip() for x in spec if str(x).strip()]
        if not items:
            return (0, 0)
        lo, hi = items[0], items[-1]
    else:
        text = str(spec).strip()
        if "-" in text:
            lo, hi = [x.strip() for x in text.split("-", 1)]
        elif "," in text:
            items = [x.strip() for x in text.split(",") if x.strip()]
            lo, hi = items[0], items[-1]
        elif len(text) >= 2 and text.isalnum():
            lo, hi = text[0], text[-1]
        else:
            return (0, 0)

    if lo.isdigit() and hi.isdigit():
        a, b = int(lo), int(hi)
        if 0 <= a <= b <= 31:
            return (a, b)
    if len(lo) == 1 and len(hi) == 1 and lo.isalpha() and hi.isalpha():
        a, b = ord(lo), ord(hi)
        if a <= b:
            return (a, b)
    return (0, 0)
