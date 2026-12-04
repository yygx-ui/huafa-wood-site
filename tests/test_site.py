import os
import re
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMP_DIR = tempfile.TemporaryDirectory()
os.environ["DATABASE_PATH"] = str(Path(TEMP_DIR.name) / "test.sqlite3")

from app import VENEERS, app  # noqa: E402
from content import LOOKBOOK, PRODUCTS  # noqa: E402


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config.update(TESTING=True)
        cls.client = app.test_client()

    @classmethod
    def tearDownClass(cls):
        TEMP_DIR.cleanup()

    def test_bilingual_pages_render(self):
        routes = [
            "/zh/",
            "/en/",
            "/zh/collections/doors/",
            "/en/collections/doors/",
            "/zh/collections/hardware/",
            "/en/collections/hardware/",
            "/zh/veneers/",
            "/en/veneers/",
            "/zh/craft/",
            "/en/craft/",
            "/zh/contact/",
            "/en/contact/",
            "/healthz",
        ]
        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)

    def test_bilingual_identity_is_present(self):
        chinese = self.client.get("/zh/").get_data(as_text=True)
        english = self.client.get("/en/").get_data(as_text=True)
        self.assertIn("华发木业", chinese)
        self.assertIn("HUAFA WOOD", chinese)
        self.assertIn("INTERIOR WOODWORK", english)
        self.assertIn("HUAFA WOOD", english)
        self.assertIn("+86 182 7963 5251", chinese)
        self.assertIn("Y1103359493@hotmail.com", english)
        self.assertIn("中国江西省吉安市遂川县", chinese)

    def test_all_catalogue_media_exists(self):
        image_paths = {
            product["image"] for items in PRODUCTS.values() for product in items
        }
        image_paths.update(item["image"] for item in VENEERS)
        image_paths.update(item[0] for item in LOOKBOOK)
        image_paths.update(
            {
                "images/board-stack.jpg",
                "images/door-detail.jpg",
                "images/handle-detail.jpg",
                "images/project-door.jpg",
                "images/qr-whatsapp.jpg",
                "images/qr-wechat.jpg",
                "images/structural-options.jpg",
            }
        )
        missing = [
            image_path for image_path in image_paths if not (ROOT / "static" / image_path).exists()
        ]
        self.assertEqual(missing, [])

    def test_inquiry_form_records_submission(self):
        contact_page = self.client.get("/en/contact/").get_data(as_text=True)
        token_match = re.search(r'name="csrf_token" value="([^"]+)"', contact_page)
        self.assertIsNotNone(token_match)
        response = self.client.post(
            "/en/contact/",
            data={
                "csrf_token": token_match.group(1),
                "name": "Test project",
                "company": "Test studio",
                "contact_info": "test@example.com",
                "product": "Walnut Veneer Interior Door",
                "message": "Please send a sample and quotation.",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Your enquiry has been recorded", response.data)

    def test_invalid_enquiry_is_rejected(self):
        contact_page = self.client.get("/zh/contact/").get_data(as_text=True)
        token_match = re.search(r'name="csrf_token" value="([^"]+)"', contact_page)
        response = self.client.post(
            "/zh/contact/",
            data={"csrf_token": token_match.group(1), "name": ""},
            follow_redirects=True,
        )
        self.assertIn("请检查必填项".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
