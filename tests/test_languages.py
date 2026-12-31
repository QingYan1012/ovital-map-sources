"""Keep localized presentation separate from source files and QR payloads."""
import json
from pathlib import Path
import re
import tempfile
import unittest

from ovital_sources import i18n


ROOT = Path(__file__).resolve().parents[1]


class LocaleTests(unittest.TestCase):
    def test_matching_catalogs(self):
        packs = i18n.catalog()
        self.assertEqual(len(packs), 8)
        for k, label in packs["zh-CN"].items():
            self.assertEqual(k, label)
        self.assertEqual(packs["en"]["高德卫星影像图"], "Amap Satellite")
        self.assertEqual(packs["zh-TW"]["图源库"], "圖源庫")

    def test_duplicate_and_empty_labels(self):
        for text in ['{"abc":"first","abc":"second"}', '{"abc":""}', '{"abc":"  "}']:
            with self.assertRaises(ValueError):
                json.loads(text, object_pairs_hook=i18n.unique)

    def test_static_interface_coverage(self):
        root = ROOT / "ovital_sources"
        paths = [root / "portal.py", root / "performance.py"]
        paths.extend(p for p in (root / "templates").iterdir()
                     if p.suffix in {".html", ".js"} and p.name != "language.js")
        words = set()
        for path in paths:
            content = path.read_text(encoding="utf8")
            if path.name == "workspace.html":
                content = re.sub(r'<label class="localePicker".*?</label>', '', content, flags=re.S)
            words.update(i18n.PHRASE.findall(content))
        self.assertEqual(words - i18n.catalog()["zh-CN"].keys(), set())

    def test_published_packs_are_reproducible(self):
        with tempfile.TemporaryDirectory() as tmp:
            i18n.write_packs(Path(tmp))
            for code in i18n.LANGUAGES:
                if code == "zh-CN":
                    continue
                name = Path("i18n") / (code + ".js")
                self.assertEqual((Path(tmp)/name).read_text(encoding="utf8"),
                                 (ROOT/"docs"/name).read_text(encoding="utf8"))

    def test_links(self):
        self.assertIn(i18n.navigation(), (ROOT/"README.md").read_text(encoding="utf8"))
        for code in i18n.LANGUAGES:
            if code == "zh-CN":
                continue
            path = ROOT/"readme"/f"README.{code}.md"
            text = path.read_text(encoding="utf8")
            self.assertIn("?lang="+code, text)
            self.assertIn("ACCESS_KEY", text)
            self.assertIn("#cf-worker", text)
            for link in re.findall(r'\]\((\.\.?/[^)#]+)', text):
                self.assertTrue((path.parent/link).is_file(), link)

    def test_localized_overlay_guides(self):
        for code in i18n.LANGUAGES:
            if code == "zh-CN":
                continue
            page = (ROOT / "readme" / f"README.{code}.md").read_text(encoding="utf8")
            with self.subTest(language=code):
                images = re.findall(r'<img src="[^"]*/([0-9]+)[.]png" width="224"', page)
                self.assertEqual(images, ["811", "810", "812", "801", "800", "201",
                                          "803", "802", "804", "821", "820", "822"])
                for term in ("Wayback", "958", "959", "429", f"?lang={code}#mapbox"):
                    self.assertIn(term, page)

    def test_built_pages(self):
        for name in ("docs/index.html", "docs/quality.html", "dist/quality.html"):
            html = (ROOT/name).read_text(encoding="utf8")
            self.assertEqual(html.count('id="locale"'), 1)
            self.assertIn("ovitalText(s.name)", html)
            self.assertIn("name: s.name", html)
            self.assertIn("ovobj_qr: s.ovobj_qr", html)
            for lang in i18n.LANGUAGES:
                self.assertIn(f'<option value="{lang}"', html)
