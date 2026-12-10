import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = str(Path(__file__).resolve().parent.parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from study_notes.history import extract_conversation, list_conversations


def _write_jsonl(path: Path, rows: list[dict | str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [r if isinstance(r, str) else json.dumps(r, ensure_ascii=False) for r in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class TestHistory(unittest.TestCase):
    def test_list_and_extract_filters_noise_and_resolves_truncated_fields(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            conv_dir = tmp_path / "conv-abc" / ".system_generated" / "logs"
            _write_jsonl(
                conv_dir / "transcript.jsonl",
                [
                    {"step_index": 0, "source": "SYSTEM", "type": "SYSTEM_MESSAGE", "content": "hook"},
                    {
                        "step_index": 1,
                        "source": "USER_EXPLICIT",
                        "type": "USER_INPUT",
                        "created_at": "2026-12-10T10:00:00Z",
                        "content": "<USER_REQUEST>\n幫我整理電子學 Ch05\n</USER_REQUEST>\n<ADDITIONAL_METADATA>ignored</ADDITIONAL_METADATA>",
                    },
                    {
                        "step_index": 2,
                        "source": "MODEL",
                        "type": "PLANNER_RESPONSE",
                        "created_at": "2026-12-10T10:00:05Z",
                        "thinking": "secret chain of thought",
                        "tool_calls": [{"name": "read_file"}],
                    },
                    {
                        "step_index": 3,
                        "source": "MODEL",
                        "type": "PLANNER_RESPONSE",
                        "created_at": "2026-12-10T10:00:10Z",
                        "thinking": "more thinking",
                        "content": "TRUNCATED...",
                        "truncated_fields": ["content"],
                    },
                    "not valid json line",
                ],
            )
            _write_jsonl(
                conv_dir / "transcript_full.jsonl",
                [
                    {"step_index": 0, "source": "SYSTEM", "type": "SYSTEM_MESSAGE", "content": "hook"},
                    {"step_index": 1, "source": "USER_EXPLICIT", "type": "USER_INPUT", "content": "<USER_REQUEST>\n幫我整理電子學 Ch05\n</USER_REQUEST>"},
                    {"step_index": 2, "source": "MODEL", "type": "PLANNER_RESPONSE", "tool_calls": []},
                    {"step_index": 3, "source": "MODEL", "type": "PLANNER_RESPONSE", "content": "完整 Ch05 重點：$g_m = I_C / V_T$"},
                ],
            )

            items = list_conversations(tmp_path, query="電子學")
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0]["id"], "conv-abc")
            self.assertEqual(items[0]["preview"], "幫我整理電子學 Ch05")
            self.assertEqual(items[0]["messages"], 2)

            draft = extract_conversation("conv-abc", tmp_path)
            self.assertIn("source_conversation_id: conv-abc", draft)
            self.assertIn("幫我整理電子學 Ch05", draft)
            self.assertIn("完整 Ch05 重點：$g_m = I_C / V_T$", draft)
            self.assertNotIn("secret chain of thought", draft)
            self.assertNotIn("ADDITIONAL_METADATA", draft)

    def test_extract_handles_plain_user_input_and_missing_full_transcript(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            conv_dir = tmp_path / "conv-plain" / ".system_generated" / "logs"
            _write_jsonl(
                conv_dir / "transcript.jsonl",
                [
                    {"step_index": 0, "source": "USER_EXPLICIT", "type": "USER_INPUT", "created_at": "2026-12-11T01:00:00Z", "content": "Plain question"},
                    {"step_index": 1, "source": "MODEL", "type": "PLANNER_RESPONSE", "created_at": "2026-12-11T01:00:02Z", "content": "Compact answer", "truncated_fields": ["content"]},
                ],
            )
            draft = extract_conversation("conv-plain", tmp_path)
            self.assertIn("Plain question", draft)
            self.assertIn("Compact answer", draft)

    def test_list_skips_zero_user_subagents_and_searches_beyond_100_chars(self):
        with tempfile.TemporaryDirectory() as td:
            tmp_path = Path(td)
            # Subagent conversation with 0 USER_INPUT rows
            sub_dir = tmp_path / "sub-only" / ".system_generated" / "logs"
            _write_jsonl(
                sub_dir / "transcript.jsonl",
                [
                    {"step_index": 0, "source": "MODEL", "type": "PLANNER_RESPONSE", "created_at": "2026-12-11T02:00:00Z", "content": "Report sent to parent agent."},
                ],
            )
            # Conversation whose keyword appears after char 100
            long_prompt = ("A" * 120) + " 拉普拉斯轉換重點"
            long_dir = tmp_path / "conv-long" / ".system_generated" / "logs"
            _write_jsonl(
                long_dir / "transcript.jsonl",
                [
                    {"step_index": 0, "source": "USER_EXPLICIT", "type": "USER_INPUT", "created_at": "2026-12-11T03:00:00Z", "content": long_prompt},
                    {"step_index": 1, "source": "MODEL", "type": "PLANNER_RESPONSE", "created_at": "2026-12-11T03:00:05Z", "content": "Answer"},
                ],
            )

            all_items = list_conversations(tmp_path)
            self.assertEqual([i["id"] for i in all_items], ["conv-long"])

            matched = list_conversations(tmp_path, query="拉普拉斯")
            self.assertEqual([i["id"] for i in matched], ["conv-long"])


if __name__ == "__main__":
    unittest.main()
