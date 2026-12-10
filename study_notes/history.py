"""Antigravity local conversation transcript scanner and clean Q&A draft extractor."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

DEFAULT_BRAIN_DIR = Path.home() / ".gemini" / "antigravity" / "brain"

_USER_REQUEST_RE = re.compile(r"<USER_REQUEST>(.*?)</USER_REQUEST>", re.DOTALL)


def _extract_user_text(raw: str) -> str:
    match = _USER_REQUEST_RE.search(raw)
    if match:
        return match.group(1).strip()
    return raw.strip()


def _load_full_map(full_path: Path) -> dict[int, dict[str, Any]]:
    mapping: dict[int, dict[str, Any]] = {}
    if not full_path.is_file():
        return mapping
    try:
        with full_path.open("r", encoding="utf-8", errors="replace") as f:
            for idx, line in enumerate(f):
                stripped = line.strip()
                if not stripped:
                    continue
                try:
                    row = json.loads(stripped)
                except json.JSONDecodeError:
                    continue
                if isinstance(row, dict):
                    step_idx = row.get("step_index")
                    key = step_idx if isinstance(step_idx, int) else idx
                    mapping[key] = row
    except OSError:
        pass
    return mapping


def _iter_clean_messages(logs_dir: Path, hydrate_full: bool = True) -> list[dict[str, str]]:
    compact_path = logs_dir / "transcript.jsonl"
    if not compact_path.is_file():
        return []

    full_path = logs_dir / "transcript_full.jsonl"
    full_map: dict[int, dict[str, Any]] | None = None
    messages: list[dict[str, str]] = []

    try:
        lines = compact_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []

    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        try:
            row = json.loads(stripped)
        except json.JSONDecodeError:
            continue
        if not isinstance(row, dict):
            continue

        source = row.get("source")
        row_type = row.get("type")

        if source == "USER_EXPLICIT" and row_type == "USER_INPUT":
            role = "User"
        elif source == "MODEL" and row_type == "PLANNER_RESPONSE":
            role = "Assistant"
        else:
            continue

        raw_content = row.get("content")
        if not isinstance(raw_content, str) or not raw_content.strip():
            continue

        truncated = row.get("truncated_fields")
        if hydrate_full and isinstance(truncated, list) and "content" in truncated:
            if full_map is None:
                full_map = _load_full_map(full_path)
            step_idx = row.get("step_index")
            lookup_key = step_idx if isinstance(step_idx, int) else idx
            full_row = full_map.get(lookup_key)
            if full_row and isinstance(full_row.get("content"), str) and full_row["content"].strip():
                raw_content = full_row["content"]

        text = _extract_user_text(raw_content) if role == "User" else raw_content.strip()
        if not text:
            continue

        messages.append(
            {
                "role": role,
                "created_at": str(row.get("created_at") or ""),
                "text": text,
            }
        )

    return messages


def list_conversations(
    brain_dir: Path = DEFAULT_BRAIN_DIR,
    query: str = "",
    limit: int = 50,
) -> list[dict[str, str | int]]:
    """Scan local Antigravity conversations and return filtered metadata summaries."""
    root = Path(brain_dir)
    try:
        children = list(root.iterdir()) if root.is_dir() else []
    except OSError:
        return []

    q = query.strip().lower()
    results: list[dict[str, str | int]] = []

    for child in children:
        try:
            if not child.is_dir():
                continue
            logs_dir = child / ".system_generated" / "logs"
            if not (logs_dir / "transcript.jsonl").is_file():
                continue
        except OSError:
            continue

        msgs = _iter_clean_messages(logs_dir, hydrate_full=False)
        user_msgs = [m["text"] for m in msgs if m["role"] == "User"]
        if not user_msgs:
            continue

        preview = " ".join(user_msgs[0].split())[:100]
        date_str = (msgs[-1]["created_at"] or msgs[0]["created_at"])[:10]
        sort_ts = msgs[-1]["created_at"] or msgs[0]["created_at"]

        if q:
            searchable = child.name.lower() + "\n" + "\n".join(u.lower() for u in user_msgs)
            if q not in searchable:
                continue

        results.append(
            {
                "id": child.name,
                "date": date_str,
                "preview": preview,
                "messages": len(msgs),
                "_sort_ts": sort_ts,
            }
        )

    results.sort(key=lambda item: str(item["_sort_ts"]), reverse=True)
    trimmed = results[: max(limit, 0)]
    for item in trimmed:
        item.pop("_sort_ts", None)
    return trimmed


def extract_conversation(
    conv_id: str,
    brain_dir: Path = DEFAULT_BRAIN_DIR,
) -> str:
    """Extract clean User/Assistant Q&A turns from a conversation into a Markdown draft."""
    logs_dir = Path(brain_dir) / conv_id / ".system_generated" / "logs"
    if not (logs_dir / "transcript.jsonl").is_file():
        raise FileNotFoundError(f"Transcript not found for conversation: {conv_id}")

    msgs = _iter_clean_messages(logs_dir)
    lines = [
        "# Conversation Draft",
        "",
        f"- source_conversation_id: {conv_id}",
        f"- messages: {len(msgs)}",
        "",
        "---",
        "",
    ]

    for msg in msgs:
        ts = f" ({msg['created_at'][:19]})" if msg["created_at"] else ""
        lines.append(f"## {msg['role']}{ts}")
        lines.append("")
        lines.append(msg["text"])
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
