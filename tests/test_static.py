import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ATTR_PATTERN = re.compile(r'\b(?:href|src)="([^"]+)"')


class StaticBuildTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from scripts.build_static import build

        build()

    def test_pages_exist(self):
        for language in ("zh", "en"):
            for page in ("index.html", "veneers/index.html", "craft/index.html", "contact/index.html"):
                self.assertTrue((DIST / language / page).exists(), f"{language}/{page}")

    def test_static_links_resolve(self):
        missing = []
        for html_file in DIST.rglob("*.html"):
            content = html_file.read_text(encoding="utf-8")
            for raw_url in ATTR_PATTERN.findall(content):
                parts = urlsplit(raw_url)
                if parts.scheme or parts.netloc or not parts.path or parts.path.startswith("#"):
                    continue
                target = (html_file.parent / unquote(parts.path)).resolve()
                if raw_url.endswith("/") or target.is_dir():
                    target = target / "index.html"
                if DIST.resolve() not in target.parents:
                    missing.append((html_file, raw_url, "outside dist"))
                elif not target.exists():
                    missing.append((html_file, raw_url, str(target)))
        self.assertEqual(missing, [])

    def test_contact_uses_whatsapp_in_static_build(self):
        html = (DIST / "zh" / "contact" / "index.html").read_text(encoding="utf-8")
        self.assertIn('data-static="true"', html)
        self.assertIn("https://wa.me/8618279635251", html)
        self.assertIn("Y1103359493@hotmail.com", html)
