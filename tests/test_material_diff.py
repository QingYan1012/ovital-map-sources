"""material_diff behaviour on volatile-only edits, binary changes, deletions and renames."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from ovital_sources import material_diff

ROOT = Path(__file__).resolve().parents[1]


def _git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True, stderr=subprocess.DEVNULL)


class TestMaterialDiff(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.prev = Path.cwd()
        (self.tmp / "dist" / "ovmap").mkdir(parents=True)
        (self.tmp / "data").mkdir()
        (self.tmp / "dist" / "subscription.json").write_text(
            json.dumps({"meta": {"generated_at": "2026-12-17T00:00:00Z"}, "sources": [{"map_id": 200, "health": {"latency_ms": 100}}]}),
            encoding="utf-8",
        )
        (self.tmp / "dist" / "ovmap" / "all-live.ovmap").write_bytes(b"\x89OVMAP\x00\x01binary")
        (self.tmp / "dist" / "old.json").write_text('{"a": 1}', encoding="utf-8")
        (self.tmp / "data" / "map_ids.json").write_text(json.dumps({"ids": {"a": 200}}), encoding="utf-8")
        (self.tmp / "README.md").write_text("Updated 2026-12-17T00:00:00Z 120ms\n", encoding="utf-8")
        _git(self.tmp, "init", "-q")
        _git(self.tmp, "config", "user.email", "t@example.org")
        _git(self.tmp, "config", "user.name", "t")
        _git(self.tmp, "add", "-A")
        _git(self.tmp, "commit", "-q", "-m", "base")
        os.chdir(self.tmp)

    def tearDown(self) -> None:
        os.chdir(self.prev)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_volatile_only_changes_are_not_material(self) -> None:
        (self.tmp / "dist" / "subscription.json").write_text(
            json.dumps({"meta": {"generated_at": "2026-12-18T00:00:00Z"}, "sources": [{"map_id": 200, "health": {"latency_ms": 950}}]}),
            encoding="utf-8",
        )
        (self.tmp / "README.md").write_text("Updated 2026-12-18T00:00:00Z 480ms\n", encoding="utf-8")
        self.assertFalse(material_diff.has_material_changes())

    def test_map_ids_change_is_material(self) -> None:
        (self.tmp / "data" / "map_ids.json").write_text(json.dumps({"ids": {"a": 200, "b": 201}}), encoding="utf-8")
        self.assertTrue(material_diff.has_material_changes())

    def test_binary_ovmap_change_is_material(self) -> None:
        (self.tmp / "dist" / "ovmap" / "all-live.ovmap").write_bytes(b"\x89OVMAP\x00\x02binary")
        self.assertTrue(material_diff.has_material_changes())

    def test_deleted_binary_and_text_are_material(self) -> None:
        (self.tmp / "dist" / "ovmap" / "all-live.ovmap").unlink()
        self.assertTrue(material_diff.has_material_changes())
        _git(self.tmp, "checkout", "-q", "--", "dist")
        (self.tmp / "dist" / "old.json").unlink()
        self.assertTrue(material_diff.has_material_changes())

    def test_rename_is_material(self) -> None:
        _git(self.tmp, "mv", "dist/old.json", "dist/new.json")
        self.assertTrue(material_diff.has_material_changes())

    def test_main_writes_marker_and_clears_stale(self) -> None:
        marker = self.tmp / ".material_change"
        marker.write_text("0", encoding="utf-8")
        self.assertEqual(material_diff.main(), 0)
        self.assertEqual(marker.read_text(encoding="utf-8"), "0")
        (self.tmp / "data" / "map_ids.json").write_text(json.dumps({"ids": {"a": 201}}), encoding="utf-8")
        material_diff.main()
        self.assertEqual(marker.read_text(encoding="utf-8"), "1")


class TestPublishedArtifactsConsistency(unittest.TestCase):
    def test_removed_keyed_source_absent_from_published_packs(self) -> None:
        import sys

        sys.path.insert(0, str(ROOT))
        from ovital_sources.ovmap_codec import read_ovmap_file

        sub = json.loads((ROOT / "dist" / "subscription.json").read_text(encoding="utf-8"))
        ids = {s["map_id"] for s in sub["sources"]}
        for pack in sub["ovmap_packs"]:
            srcs = read_ovmap_file(ROOT / pack["rel_path"])
            self.assertEqual(pack["count"], len(srcs), pack["rel_path"])
            self.assertEqual(pack["bytes"], (ROOT / pack["rel_path"]).stat().st_size, pack["rel_path"])
            if pack["id"] != "google-road-overlay":
                extra = {s.map_id for s in srcs} - ids
                self.assertEqual(extra, set(), pack["rel_path"])

    def test_803_fallback_name_matches_code(self) -> None:
        from ovital_sources.composites import _fallback_display_name
        from ovital_sources.ovmap_codec import read_ovmap_file
        from ovital_sources.qr_codec import decode_ovobj_qr

        feed = json.loads((ROOT / "dist" / "google-road-overlay.json").read_text(encoding="utf-8"))
        spec = json.loads((ROOT / "data" / "google_overlay_spec.json").read_text(encoding="utf-8"))
        audit = next(a for a in feed["slots_audit"] if a["map_id"] == 803)
        if not audit.get("used_fallback"):
            self.skipTest("803 primary mirror is active")
        slot = next(s for s in spec["slots"] if s["map_id"] == 803)
        src = next(s for s in feed["sources"] if s["map_id"] == 803)
        expected = _fallback_display_name(slot["name"], audit["active_mirror"], src["host"])
        self.assertEqual(src["name"], expected)
        self.assertEqual(audit["name"], expected)
        packed = next(s for s in read_ovmap_file(ROOT / "dist" / "ovmap" / "google-road-overlay.ovmap") if s.map_id == 803)
        self.assertEqual(packed.name, expected)
        qr = next(q for q in feed["qr_codes"] if q["map_id"] == 803)
        self.assertEqual(decode_ovobj_qr(qr["ovobj_qr"]).name, expected)


if __name__ == "__main__":
    unittest.main()
