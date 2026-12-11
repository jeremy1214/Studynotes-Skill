import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = str(Path(__file__).resolve().parent.parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from study_notes.config import DEFAULT_VAULT_PATH, init_vault, resolve_vault_path


class TestConfig(unittest.TestCase):
    def test_resolve_vault_path_precedence(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            cfg = tmp_path / "config.json"
            cfg.write_text(json.dumps({"vault_path": str(tmp_path / "from_cfg")}), encoding="utf-8")

            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop("STUDY_NOTES_VAULT", None)
                self.assertEqual(resolve_vault_path(None, cfg), tmp_path / "from_cfg")

            with patch.dict(os.environ, {"STUDY_NOTES_VAULT": str(tmp_path / "from_env")}, clear=False):
                self.assertEqual(resolve_vault_path(None, cfg), tmp_path / "from_env")
                self.assertEqual(resolve_vault_path(tmp_path / "from_cli", cfg), tmp_path / "from_cli")

    def test_resolve_vault_path_falls_back_to_default(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop("STUDY_NOTES_VAULT", None)
                self.assertEqual(resolve_vault_path(None, tmp_path / "missing.json"), DEFAULT_VAULT_PATH)

    def test_init_vault_creates_files_and_respects_force(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            vault = tmp_path / "StudyNotes"
            cfg = tmp_path / "config.json"
            init_vault(vault, config_path=cfg, force=False)

            self.assertTrue(vault.is_dir())
            self.assertTrue(cfg.is_file())
            self.assertEqual(json.loads(cfg.read_text(encoding="utf-8"))["vault_path"], str(vault))
            self.assertTrue((vault / "Home.md").is_file())
            guide = vault / "Obsidian_Setup_Guide.md"
            self.assertTrue(guide.is_file())
            self.assertIn("Minimal", guide.read_text(encoding="utf-8"))

            guide.write_text("custom guide", encoding="utf-8")
            init_vault(vault, config_path=cfg, force=False)
            self.assertEqual(guide.read_text(encoding="utf-8"), "custom guide")

            init_vault(vault, config_path=cfg, force=True)
            self.assertIn("Minimal", guide.read_text(encoding="utf-8"))

    def test_default_vault_path_is_cross_platform_home(self):
        self.assertEqual(DEFAULT_VAULT_PATH, Path.home() / "StudyNotes")

    def test_init_vault_interpolates_vault_path_in_setup_guide(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            vault = tmp_path / "MyCustomVault"
            cfg = tmp_path / "config.json"
            init_vault(vault, config_path=cfg, force=False)
            guide_text = (vault / "Obsidian_Setup_Guide.md").read_text(encoding="utf-8")
            self.assertIn(f"`{vault}`", guide_text)
            self.assertNotIn("{vault_path}", guide_text)

    def test_resolve_vault_path_expands_tilde_in_cli_env_and_config(self):
        expected = Path.home() / "MyStudyNotes"
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            cfg = tmp_path / "config.json"
            cfg.write_text(json.dumps({"vault_path": "~/MyStudyNotes"}), encoding="utf-8")

            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop("STUDY_NOTES_VAULT", None)
                self.assertEqual(resolve_vault_path(None, cfg), expected)

            with patch.dict(os.environ, {"STUDY_NOTES_VAULT": "~/MyStudyNotes"}, clear=False):
                self.assertEqual(resolve_vault_path(None, tmp_path / "missing.json"), expected)

            self.assertEqual(resolve_vault_path("~/MyStudyNotes", tmp_path / "missing.json"), expected)

    def test_resolve_vault_path_handles_utf8_bom_non_dict_json_and_blank_cli(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            bom_cfg = tmp_path / "bom_config.json"
            bom_cfg.write_bytes(
                ("\ufeff" + json.dumps({"vault_path": str(tmp_path / "bom_vault")})).encode("utf-8")
            )
            bad_cfg = tmp_path / "bad_config.json"
            bad_cfg.write_text("[]", encoding="utf-8")

            with patch.dict(os.environ, {}, clear=False):
                os.environ.pop("STUDY_NOTES_VAULT", None)
                self.assertEqual(resolve_vault_path("   ", bom_cfg), tmp_path / "bom_vault")
                self.assertEqual(resolve_vault_path(None, bad_cfg), DEFAULT_VAULT_PATH)

    def test_init_vault_expands_tilde_and_resolves_relative_path(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            cfg = tmp_path / "config.json"
            old_cwd = Path.cwd()
            try:
                os.chdir(tmp_path)
                created = init_vault(Path("rel_vault"), config_path=cfg, force=False)
            finally:
                os.chdir(old_cwd)

            saved_vault = Path(json.loads(cfg.read_text(encoding="utf-8"))["vault_path"])
            self.assertTrue(saved_vault.is_absolute())
            self.assertEqual(created["vault"], saved_vault)
            self.assertEqual(saved_vault.name, "rel_vault")


if __name__ == "__main__":
    unittest.main()
