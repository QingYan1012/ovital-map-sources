"""Detect material (non-volatile) changes in generated artifacts.

Used by CI to skip empty auto-update commits when only latency/timestamps churn.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

VOLATILE_KEYS = frozenset(
    {
        "latency_ms",
        "verified_at",
        "generated_at",
        "generated_date",
        "checked_at",
        "last_crawled_at",
        "last_ok",
        "last_seen",
        "avg_ms",
        "tile_bytes",
        "mime",
        "http_status",
    }
)

# Formats whose content is compared byte-for-byte (any change is material).
BINARY_SUFFIXES = frozenset({".ovmap", ".png", ".jpg", ".jpeg", ".webp", ".gif", ".zip"})

_ISO_RE = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|\+00:00)")
_MS_RE = re.compile(r"\b\d{2,5}\s*ms\b", re.I)

MARKER = Path(".material_change")


def strip_volatile(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: strip_volatile(v) for k, v in obj.items() if k not in VOLATILE_KEYS}
    if isinstance(obj, list):
        return [strip_volatile(x) for x in obj]
    return obj


def normalize_text(text: str) -> str:
    text = re.sub(r"<!--perf-->.*?<!--/perf-->", "", text, flags=re.S)
    text = _ISO_RE.sub("<TS>", text)
    text = _MS_RE.sub("<MS>", text)
    return text


def _material_text(path_name: str, raw: bytes) -> str:
    text = raw.decode("utf-8", errors="ignore").replace("\r\n", "\n").replace("\r", "\n")
    if path_name.lower().endswith(".json"):
        try:
            return json.dumps(
                strip_volatile(json.loads(text)),
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )
        except Exception:
            return normalize_text(text)
    return normalize_text(text)


def material_blob(path: Path, text: str | None = None) -> str:
    raw = (text if text is not None else path.read_text(encoding="utf-8", errors="ignore")).encode("utf-8")
    return _material_text(path.name, raw)


def _git_show_bytes(path: str, ref: str = "HEAD") -> bytes | None:
    try:
        return subprocess.check_output(
            ["git", "show", f"{ref}:{path}"],
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        return None


def _status_entries() -> list[tuple[str, str, str | None]]:
    """Return (index_status, worktree_status, path, orig_path) style entries.

    Uses NUL-delimited porcelain so paths with spaces, quotes, or non-ASCII
    characters are never mis-parsed. For renames/copies, orig_path is returned.
    """
    out = subprocess.check_output(
        ["git", "status", "--porcelain=v1", "-z", "-uall"],
    )
    tokens = out.split(b"\0")
    entries: list[tuple[str, str, str, str | None]] = []
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        i += 1
        if len(tok) < 4:
            continue
        x, y = chr(tok[0]), chr(tok[1])
        path = tok[3:].decode("utf-8", errors="surrogateescape")
        orig: str | None = None
        if x in ("R", "C") or y in ("R", "C"):
            if i < len(tokens):
                orig = tokens[i].decode("utf-8", errors="surrogateescape")
                i += 1
        entries.append((x, y, path, orig))
    return entries  # type: ignore[return-value]


def _path_changed_materially(path: str, old_path: str | None = None) -> bool:
    p = Path(path)
    old = _git_show_bytes(old_path or path)
    if not p.exists() or not p.is_file():
        # Deleted (or replaced by a directory): material if it existed in HEAD.
        return old is not None or _git_show_bytes(path) is not None
    new = p.read_bytes()
    if old is None:
        return True  # new / untracked file
    if path == "dist/performance.json" and not old_path:
        return False
    if new == old:
        return False
    suffix = p.suffix.lower()
    if suffix in BINARY_SUFFIXES:
        return True
    return _material_text(path, new) != _material_text(old_path or path, old)


def has_material_changes() -> bool:
    """Return True if the working tree (incl. index) differs from HEAD materially."""
    for x, y, path, orig in _status_entries():
        if _path_changed_materially(path, orig):
            return True
        # A rename also removes the original path; compare it explicitly if the
        # destination turned out identical to something else.
        if orig is not None:
            # A rename/copy changes published paths even when content is identical.
            return True
    return False


def main() -> int:
    # Remove any stale marker first so a crash can never leave an old "0" behind.
    try:
        MARKER.unlink()
    except FileNotFoundError:
        pass
    try:
        changed = has_material_changes()
    except Exception as exc:  # fail safe: treat unknown state as material
        print(f"material_diff error, assuming material change: {exc}")
        changed = True
    print("material_change=" + ("yes" if changed else "no"))
    MARKER.write_text("1" if changed else "0", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
