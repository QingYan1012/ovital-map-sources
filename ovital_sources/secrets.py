"""Shared URL secret detection and redaction helpers.

Kept outside publisher so health_tracker / deduplicator do not import upward.
"""

from __future__ import annotations

import re

_SECRET_QUERY_RE = re.compile(
    r"(?i)([?&](?:access_token|token|apikey|api_key|key|app_code|connectId|tk|secret|auth|signature|gtoken)=)([^&#\s]+)"
)
_TK_QUERY_RE = re.compile(r"(?i)([?&]tk=)([^&#\s]+)")
_PLACEHOLDER_TOKEN_RE = re.compile(
    r"(?i)^(?:YOUR_[A-Z0-9_]+|INSERT[_A-Z0-9]*|<[^>\s]+>|demo\d*|your[-_]?key)$"
)
TIANDITU_TK_PLACEHOLDER = "YOUR_TIANDITU_TK"
_ENCODED_GTOKEN_RE = re.compile(r"(?i)(gtoken(?:%3d|=))([^&#\s\"']+)")
_PREVIEW_KEY_PATH_RE = re.compile(r"(?i)(preview_key_)([^/?#&\s\"']+)")
_PRIVATE_TOKEN_RE = re.compile(
    r"\b(?:(?:sk|pk)\.eyJ[A-Za-z0-9._-]+|AIza[0-9A-Za-z_-]{35}|gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{22,}|AKIA[0-9A-Z]{16})\b"
)

# Third-party commercial tile hosts that require a personal API key.
# Discovered live URLs that embed these keys should not be republished as free live sources.
_KEYED_THIRD_PARTY_HOST_MARKERS: tuple[str, ...] = (
    "tile.thunderforest.com",
    "api.mapbox.com",
    "tiles.mapbox.com",
    "api.tiles.openaip.net",
    "tile.jawg.io",
    "tile.stadiamaps.com",
)


def contains_private_secret(text: str) -> bool:
    """Return True if text contains a known secret token pattern (Mapbox sk/pk, Google AIza, GitHub, AWS)."""
    return bool(text and _PRIVATE_TOKEN_RE.search(text))


def redact_url_secrets(url: str) -> str:
    """Redact API keys and tokens from diagnostic / ledger URLs so secret scanners never trigger."""
    masked = _SECRET_QUERY_RE.sub(r"\1<REDACTED>", url)
    masked = _ENCODED_GTOKEN_RE.sub(r"\1<REDACTED>", masked)
    masked = _PREVIEW_KEY_PATH_RE.sub(r"\1<REDACTED>", masked)
    return _PRIVATE_TOKEN_RE.sub("<REDACTED_TOKEN>", masked)


def has_embedded_api_key_query(url_or_path: str) -> bool:
    """Return True if a URL/path carries a query parameter that looks like an API key."""
    return bool(url_or_path and _SECRET_QUERY_RE.search(url_or_path))


def is_keyed_third_party_host(host: str) -> bool:
    """Return True for commercial hosts that belong in keyed_templates, not free live feeds."""
    low = (host or "").lower()
    return any(marker in low for marker in _KEYED_THIRD_PARTY_HOST_MARKERS)


def is_placeholder_token(value: str) -> bool:
    """Return True for documented key placeholders and short unit-test dummy tokens."""
    return bool(value) and bool(_PLACEHOLDER_TOKEN_RE.match(value.strip()))


def sanitize_tianditu_key(url_or_path: str) -> tuple[str, bool]:
    """Replace embedded personal Tianditu tk values with the public placeholder.

    Returns `(sanitized, requires_key)`. Demo tokens used only in unit tests are kept.
    """
    text = url_or_path or ""
    requires_key = False

    def _replace(match: re.Match[str]) -> str:
        nonlocal requires_key
        value = match.group(2)
        if is_placeholder_token(value):
            if value.upper().startswith("YOUR_"):
                requires_key = True
            return match.group(0)
        requires_key = True
        return f"{match.group(1)}{TIANDITU_TK_PLACEHOLDER}"

    return _TK_QUERY_RE.sub(_replace, text), requires_key


def should_exclude_from_live_publish(host: str, url_path: str, *, origin: str = "") -> bool:
    """Exclude discovered third-party keyed tile URLs from the public live subscription.

    Curated Tianditu sources use the YOUR_TIANDITU_TK placeholder and stay out of the free live
    feed; commercial Thunderforest/Mapbox/etc. with embedded apikey are templates.
    """
    if not has_embedded_api_key_query(url_path) and not has_embedded_api_key_query(host):
        return False
    if is_keyed_third_party_host(host):
        return True
    # Non-curated discoveries that somehow carry apikey/token query params
    origin_low = (origin or "").lower()
    if origin_low.startswith("curated"):
        return False
    if "tianditu" in (host or "").lower():
        # Allow curated-style tianditu; drop random discovered copies with embedded tk
        return not origin_low.startswith("curated") and origin_low not in {"", "previous-live"}
    return bool(has_embedded_api_key_query(url_path))
