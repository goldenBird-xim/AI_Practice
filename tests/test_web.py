import tempfile
import unittest
from pathlib import Path

from app import create_app


class WebTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        notes = Path(self.temp_dir.name)
        (notes / "example.md").write_text(
            "A virtual environment keeps project packages separate.", encoding="utf-8"
        )
        self.client = create_app(notes).test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_home_page_and_search(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        response = self.client.post("/", data={"question": "virtual environment", "mode": "search"})
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"example.md", response.data)
        self.assertIn(b"keeps project packages separate", response.data)

    def test_blank_question_is_rejected(self):
        response = self.client.post("/", data={"question": "   "})
        self.assertIn(b"Please enter a question", response.data)


if __name__ == "__main__":
    unittest.main()
