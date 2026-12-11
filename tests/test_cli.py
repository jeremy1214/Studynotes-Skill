import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RUN_CLI = Path(__file__).resolve().parent.parent / "run_cli.py"


class TestCLI(unittest.TestCase):
    def test_run_cli_from_arbitrary_cwd_init_save_and_rebuild(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            vault = tmp_path / "Vault"
            cfg = tmp_path / "config.json"
            body_file = tmp_path / "note_body.md"
            body_file.write_text("> [!note] 公式\n> $$V = IR$$\n", encoding="utf-8")

            subprocess.run(
                [sys.executable, str(RUN_CLI), "init", "--vault", str(vault), "--config", str(cfg)],
                cwd=str(tmp_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            self.assertTrue((vault / "Home.md").is_file())

            r_save = subprocess.run(
                [
                    sys.executable,
                    str(RUN_CLI),
                    "save",
                    "--vault", str(vault),
                    "--semester", "大二上",
                    "--course", "電子學1",
                    "--type", "chapter",
                    "--title", "Ch05 重點",
                    "--chapter", "Ch05",
                    "--tags", "BJT,小訊號",
                    "--content-file", str(body_file),
                ],
                cwd=str(tmp_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            payload = json.loads(r_save.stdout)
            saved = Path(payload["saved_path"])
            self.assertTrue(saved.is_file())
            idx_text = (vault / "大二上" / "電子學1" / "_Index.md").read_text(encoding="utf-8")
            self.assertIn("[[大二上/電子學1/chapters/Ch05 重點|Ch05 重點]]", idx_text)

    def test_run_cli_export_history_list_and_extract(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            brain = tmp_path / "brain"
            logs = brain / "conv-1" / ".system_generated" / "logs"
            logs.mkdir(parents=True)
            (logs / "transcript.jsonl").write_text(
                json.dumps(
                    {
                        "step_index": 0,
                        "source": "USER_EXPLICIT",
                        "type": "USER_INPUT",
                        "created_at": "2026-12-11T00:00:00Z",
                        "content": "<USER_REQUEST>微方 Ch3</USER_REQUEST>",
                    },
                    ensure_ascii=False,
                )
                + "\n"
                + json.dumps(
                    {
                        "step_index": 1,
                        "source": "MODEL",
                        "type": "PLANNER_RESPONSE",
                        "created_at": "2026-12-11T00:00:05Z",
                        "content": "齊次方程解法",
                    },
                    ensure_ascii=False,
                )
                + "\n",
                encoding="utf-8",
            )
            out_md = tmp_path / "draft.md"
            r_list = subprocess.run(
                [sys.executable, str(RUN_CLI), "export-history", "list", "--brain-dir", str(brain), "--query", "微方"],
                cwd=str(tmp_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            self.assertIn("conv-1", r_list.stdout)

            subprocess.run(
                [sys.executable, str(RUN_CLI), "export-history", "extract", "conv-1", "--brain-dir", str(brain), "--out", str(out_md)],
                cwd=str(tmp_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            self.assertIn("齊次方程解法", out_md.read_text(encoding="utf-8"))

    def test_run_cli_save_strips_bom_and_accepts_utf8_stdin(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            vault = tmp_path / "Vault"
            bom_file = tmp_path / "bom_body.md"
            bom_file.write_bytes("\ufeff> [!abstract] 核心觀念\n> BOM 測試\n".encode("utf-8"))

            r1 = subprocess.run(
                [
                    sys.executable, str(RUN_CLI), "save",
                    "--vault", str(vault),
                    "--semester", "大二上", "--course", "電子學1", "--type", "chapter",
                    "--title", "BOM 測試", "--content-file", str(bom_file),
                ],
                cwd=str(tmp_path), capture_output=True, text=True, encoding="utf-8", check=True,
            )
            saved1 = Path(json.loads(r1.stdout)["saved_path"])
            self.assertNotIn("\ufeff", saved1.read_text(encoding="utf-8"))

            r2 = subprocess.run(
                [
                    sys.executable, str(RUN_CLI), "save",
                    "--vault", str(vault),
                    "--semester", "大二上", "--course", "電子學1", "--type", "problem",
                    "--title", "Stdin 測試", "--content-file", "-",
                ],
                input="> [!tip] 中文標準輸入\n",
                cwd=str(tmp_path), capture_output=True, text=True, encoding="utf-8", check=True,
            )
            saved2 = Path(json.loads(r2.stdout)["saved_path"])
            self.assertIn("中文標準輸入", saved2.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
