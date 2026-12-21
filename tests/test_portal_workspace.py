"""Regression checks for the generated offline portal and direct-deploy links."""
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

from ovital_sources.publisher import build_portal_html, build_readme
from ovital_sources.search_aliases import romanize

ROOT = Path(__file__).resolve().parents[1]


class Markup(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []
        self.scripts = []
        self.controls = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.append(attrs["id"])
            self.controls[attrs["id"]] = attrs
        if tag == "a":
            self.links.append(attrs.get("href", ""))
        if tag == "script" and "src" in attrs:
            self.scripts.append(attrs["src"])


class TestWorkspace(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def read(path):
            return json.loads((ROOT / path).read_text(encoding="utf8"))

        sub = read("dist/subscription.json")
        keys = read("data/keyed_templates.json")
        cls.page = build_portal_html(sub, keys, report=read("dist/quality.json"),
                                     folder=ROOT / "dist", root=ROOT)
        cls.markup = Markup()
        cls.markup.feed(cls.page)
        cls.doc = build_readme(sub, keys, sub["meta"]["origin_stats"])

    def test_visible_deployment(self):
        before, after = self.doc.split('id="direct-deploy"')
        self.assertIn("](#direct-deploy)", before)
        self.assertEqual(before.count("<details>"), before.count("</details>"))
        self.assertIn("AI 一键部署提示词", after.split('id="picks"')[0])
        self.assertIn("#cf-worker", after)
        self.assertIn("#cf-worker", self.markup.links)
        self.assertEqual(self.markup.controls["cfKey"]["type"], "password")

    def test_portal_controls(self):
        self.assertEqual(len(set(self.markup.ids)), len(self.markup.ids))
        self.assertFalse(self.markup.scripts)
        for key in ("mapPane", "split", "road", "dates", "bench", "dockQuery",
                    "groupSelect", "themeBtn", "batchPics", "mobileBar", "cf-worker"):
            self.assertIn(key, self.markup.ids)
        for link in self.markup.links:
            if link.startswith("#") and len(link) > 1:
                self.assertIn(link[1:], self.markup.ids)

    def test_pinyin(self):
        self.assertEqual(romanize("高德卫星"), "gaodeweixing gdwx")
        self.assertIn("tengxun", romanize("腾讯地图"))

    @unittest.skipUnless(shutil.which("node"), "Node is optional")
    def test_rendered_javascript(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "portal.js"
            scripts = re.findall(r"<script>(.*?)</script>", self.page, re.S)
            self.assertGreaterEqual(len(scripts), 3)
            path.write_text("\n;\n".join(scripts), encoding="utf8")
            subprocess.run(["node", "--check", str(path)], check=True)
