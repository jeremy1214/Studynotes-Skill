import sys
import tempfile
import unittest
from pathlib import Path

ROOT = str(Path(__file__).resolve().parent.parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from study_notes.indexer import AUTO_GEN_BANNER, rebuild_index
from study_notes.notes import save_note


class TestIndexer(unittest.TestCase):
    def test_rebuild_index_generates_home_and_course_mocs_in_natural_order(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            save_note(tmp_path, "大二上", "電子學1", "chapter", "Ch10 放大器", "b", chapter="Ch10", today="2026-12-11")
            save_note(tmp_path, "大二上", "電子學1", "chapter", "Ch2 二極體", "b", chapter="Ch2", today="2026-12-11")
            save_note(tmp_path, "大二上", "電子學1", "problem", "Quiz3 Q2", "b", chapter="Ch5", today="2026-12-11")
            save_note(tmp_path, "大二上", "統計學", "cheatsheet", "迴歸公式卡", "b", today="2026-12-11")

            stats = rebuild_index(tmp_path)
            self.assertEqual(stats, {"notes": 4, "courses": 2, "semesters": 1})

            home = (tmp_path / "Home.md").read_text(encoding="utf-8")
            self.assertIn(AUTO_GEN_BANNER, home)
            self.assertIn("[[大二上/電子學1/_Index|電子學1]]", home)
            self.assertIn("[[大二上/統計學/_Index|統計學]]", home)

            elec_idx = (tmp_path / "大二上" / "電子學1" / "_Index.md").read_text(encoding="utf-8")
            self.assertIn(AUTO_GEN_BANNER, elec_idx)
            self.assertLess(elec_idx.index("Ch2 二極體"), elec_idx.index("Ch10 放大器"))
            self.assertIn("[[大二上/電子學1/problems/Quiz3 Q2|Quiz3 Q2]]", elec_idx)

    def test_rebuild_index_ignores_system_dirs_and_handles_manual_notes(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            (tmp_path / ".obsidian").mkdir()
            (tmp_path / ".obsidian" / "workspace.md").write_text("ignore me", encoding="utf-8")
            (tmp_path / ".trash").mkdir()
            (tmp_path / ".trash" / "deleted.md").write_text("ignore me", encoding="utf-8")
            (tmp_path / "Obsidian_Setup_Guide.md").write_text("guide", encoding="utf-8")

            manual_dir = tmp_path / "大二上" / "微分方程"
            manual_dir.mkdir(parents=True)
            (manual_dir / "隨手筆記.md").write_text("# No frontmatter here\n", encoding="utf-8")

            stats = rebuild_index(tmp_path)
            self.assertEqual(stats, {"notes": 1, "courses": 1, "semesters": 1})
            idx = (manual_dir / "_Index.md").read_text(encoding="utf-8")
            self.assertIn("[[大二上/微分方程/隨手筆記|隨手筆記]]", idx)


if __name__ == "__main__":
    unittest.main()
