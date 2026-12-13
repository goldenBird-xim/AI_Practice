import tempfile
import unittest
from pathlib import Path

from note_assistant import NoteAssistant, TokenEmbeddings


class NoteAssistantTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.notes = Path(self.temp_dir.name)
        (self.notes / "python.md").write_text(
            "A virtual environment isolates Python packages for one project.", encoding="utf-8"
        )
        (self.notes / "security.txt").write_text(
            "A CSRF token helps reject an unwanted form submission.", encoding="utf-8"
        )
        self.assistant = NoteAssistant(self.notes)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_retrieves_passage_with_its_source(self):
        hits = self.assistant.search("Why use a virtual environment?")
        self.assertTrue(hits)
        self.assertEqual(hits[0].source, "python.md")
        self.assertIn("isolates Python packages", hits[0].passage)

    def test_unrelated_question_has_no_results(self):
        self.assertEqual(self.assistant.search("elephant astronomy"), [])

    def test_long_note_is_split_and_keeps_source(self):
        (self.notes / "long.md").write_text("database indexing. " * 100, encoding="utf-8")
        self.assistant.reload()
        self.assertGreater(self.assistant.chunk_count, self.assistant.source_count)
        self.assertEqual(self.assistant.search("database indexing")[0].source, "long.md")

    def test_local_embedding_is_deterministic(self):
        embeddings = TokenEmbeddings()
        self.assertEqual(embeddings.embed_query("Python package"), embeddings.embed_query("Python package"))
        self.assertNotEqual(embeddings.embed_query("Python package"), embeddings.embed_query("CSRF token"))


if __name__ == "__main__":
    unittest.main()
