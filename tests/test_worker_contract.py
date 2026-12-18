"""Lightweight contract checks for the Cloudflare Worker source (no Wrangler runtime)."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKER = (ROOT / "workers" / "google-tile-proxy" / "worker.js").read_text(encoding="utf-8")
WRANGLER = (ROOT / "workers" / "google-tile-proxy" / "wrangler.toml").read_text(encoding="utf-8")
README = (ROOT / "workers" / "google-tile-proxy" / "README.md").read_text(encoding="utf-8")


class TestWorkerContract(unittest.TestCase):
    def test_fail_closed_access_key_and_extra_routes(self) -> None:
        self.assertIn("ACCESS_KEY", WORKER)
        self.assertIn('url.pathname === "/bing"', WORKER)
        self.assertIn('url.pathname === "/esri"', WORKER)
        self.assertIn('url.pathname === "/vt"', WORKER)
        self.assertIn('url.pathname === "/kh"', WORKER)
        self.assertIn("必填", WRANGLER)
        self.assertIn("/bing", README)
        self.assertIn("/esri", README)


if __name__ == "__main__":
    unittest.main()
