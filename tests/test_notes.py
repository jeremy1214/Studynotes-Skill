import sys
import tempfile
import unittest
from pathlib import Path

ROOT = str(Path(__file__).resolve().parent.parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from study_notes.frontmatter import parse_frontmatter
from study_notes.notes import save_note


class TestNotes(unittest.TestCase):
    def test_save_note_creates_structured_path_and_frontmatter(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            path = save_note(
                vault_path=tmp_path,
                semester="大二上",
                course="電子學1",
                note_type="chapter",
                title="Ch05: BJT 小訊號",
                body="> [!abstract] 核心觀念\n> $g_m = I_C / V_T$\n",
                chapter="Ch05",
                tags=["BJT", "小訊號"],
                source_conversation_id="conv-123",
                today="2026-12-11",
            )
            self.assertEqual(path, tmp_path / "大二上" / "電子學1" / "chapters" / "Ch05_ BJT 小訊號.md")
            meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
            self.assertEqual(meta["title"], "Ch05: BJT 小訊號")
            self.assertEqual(meta["type"], "chapter")
            self.assertEqual(meta["chapter"], "Ch05")
            self.assertEqual(meta["tags"], ["BJT", "小訊號"])
            self.assertEqual(meta["created"], "2026-12-11")
            self.assertEqual(meta["updated"], "2026-12-11")
            self.assertEqual(meta["source_conversation_id"], "conv-123")
            self.assertIn("$g_m = I_C / V_T$", body)

    def test_save_note_append_preserves_manual_edits_and_merges_tags(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            p1 = save_note(
                vault_path=tmp_path,
                semester="大二上",
                course="電子學1",
                note_type="problem",
                title="Quiz3 Q2",
                body="Original body\n\n---\nManual user note\n",
                tags=["BJT"],
                today="2026-12-10",
            )
            p2 = save_note(
                vault_path=tmp_path,
                semester="大二上",
                course="電子學1",
                note_type="problem",
                title="Quiz3 Q2",
                body="Extra derivation",
                tags=["BJT", "Quiz3"],
                on_conflict="append",
                today="2026-12-11",
            )
            self.assertEqual(p1, p2)
            meta, body = parse_frontmatter(p2.read_text(encoding="utf-8"))
            self.assertEqual(meta["created"], "2026-12-10")
            self.assertEqual(meta["updated"], "2026-12-11")
            self.assertEqual(meta["tags"], ["BJT", "Quiz3"])
            self.assertIn("Manual user note", body)
            self.assertIn("## 補充 (2026-12-11)\n\nExtra derivation", body)

    def test_save_note_new_and_overwrite_modes(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            p1 = save_note(tmp_path, "大二上", "微方", "cheatsheet", "Ch3公式", "v1", today="2026-12-11")
            p2 = save_note(tmp_path, "大二上", "微方", "cheatsheet", "Ch3公式", "v2", on_conflict="new", today="2026-12-11")
            self.assertEqual(p2.name, "Ch3公式-2.md")

            p3 = save_note(tmp_path, "大二上", "微方", "cheatsheet", "Ch3公式", "v3", on_conflict="overwrite", today="2026-12-12")
            self.assertEqual(p3, p1)
            _, body = parse_frontmatter(p3.read_text(encoding="utf-8"))
            self.assertEqual(body.strip(), "v3")

    def test_save_note_rejects_invalid_type_or_conflict(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            with self.assertRaises(ValueError):
                save_note(tmp_path, "大二上", "電子學1", "invalid", "Title", "Body")
            with self.assertRaises(ValueError):
                save_note(tmp_path, "大二上", "電子學1", "chapter", "Title", "Body", on_conflict="bad")


if __name__ == "__main__":
    unittest.main()
