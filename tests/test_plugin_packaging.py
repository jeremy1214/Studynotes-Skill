import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from study_notes import __version__
from study_notes.frontmatter import parse_frontmatter

ALLOWED_PLUGIN_KEYS = {
    "name",
    "displayName",
    "version",
    "description",
    "logo",
    "suggestedPrompts",
    "author",
    "homepage",
    "repository",
    "disabled",
}

FORBIDDEN_PERSONAL_STRINGS = (
    r"D:\Tools\noterManager",
    "D:/Tools/noterManager",
    r"D:\University\StudyNotes",
    "D:/University/StudyNotes",
    r"C:\Users\jerem",
    "C:/Users/jerem",
    "jerem",
)


class TestPluginPackaging(unittest.TestCase):
    def test_plugin_manifest_is_valid_antigravity_schema(self):
        manifest_path = ROOT / "plugin.json"
        self.assertTrue(manifest_path.is_file(), "plugin.json must exist at repository root")
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)
        self.assertTrue(set(data.keys()).issubset(ALLOWED_PLUGIN_KEYS))
        self.assertEqual(data.get("name"), "study-notes")
        self.assertTrue(str(data.get("displayName", "")).strip())
        self.assertEqual(data.get("version"), __version__)
        self.assertTrue(str(data.get("description", "")).strip())
        prompts = data.get("suggestedPrompts")
        self.assertIsInstance(prompts, list)
        self.assertEqual(len(prompts), 3)
        for prompt in prompts:
            self.assertIsInstance(prompt, str)
            self.assertTrue(prompt.strip())

    def test_study_note_skill_frontmatter_and_portability(self):
        skill_path = ROOT / "skills" / "study-note" / "SKILL.md"
        self.assertTrue(skill_path.is_file(), "skills/study-note/SKILL.md must exist")
        raw = skill_path.read_text(encoding="utf-8")
        meta, body = parse_frontmatter(raw)
        self.assertEqual(meta.get("name"), "study-note")
        desc = str(meta.get("description", ""))
        self.assertTrue(desc.startswith("Use when "), f"description must start with 'Use when ': {desc!r}")
        self.assertLessEqual(len(desc), 1024)
        self.assertTrue(body.strip())

        for forbidden in FORBIDDEN_PERSONAL_STRINGS:
            self.assertNotIn(forbidden, raw)

        cli_from_skill = (skill_path.parent / ".." / ".." / "run_cli.py").resolve()
        self.assertEqual(cli_from_skill, (ROOT / "run_cli.py").resolve())
        self.assertTrue(cli_from_skill.is_file())

    def test_mit_license_exists(self):
        license_path = ROOT / "LICENSE"
        self.assertTrue(license_path.is_file(), "LICENSE must exist at repository root")
        self.assertIn("MIT License", license_path.read_text(encoding="utf-8"))

    def test_no_personal_paths_in_repo_files(self):
        self_path = Path(__file__).resolve()
        candidates = [
            ROOT / "README.md",
            ROOT / "config.example.json",
            ROOT / "plugin.json",
            ROOT / "run_cli.py",
            ROOT / "skills" / "study-note" / "SKILL.md",
            *sorted((ROOT / "study_notes").glob("*.py")),
            *sorted((ROOT / "tests").glob("*.py")),
        ]
        for path in candidates:
            if path.resolve() == self_path or not path.is_file():
                continue
            text = path.read_text(encoding="utf-8")
            for forbidden in FORBIDDEN_PERSONAL_STRINGS:
                self.assertNotIn(
                    forbidden,
                    text,
                    f"Found personal path {forbidden!r} in {path.relative_to(ROOT)}",
                )


if __name__ == "__main__":
    unittest.main()
