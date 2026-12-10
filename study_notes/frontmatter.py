"""Stdlib YAML frontmatter parser/serializer, filename sanitizer, and natural sort."""

from __future__ import annotations

import json
import re
from typing import Any

_ILLEGAL_WIN_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]+')
_RESERVED_WIN_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}
_MULTI_SPACE = re.compile(r"\s+")
_DIGIT_SPLIT = re.compile(r"(\d+)")

_PREFERRED_KEY_ORDER = [
    "title",
    "semester",
    "course",
    "type",
    "chapter",
    "tags",
    "created",
    "updated",
    "source_conversation_id",
]


def sanitize_filename(title: str) -> str:
    """Return a Windows-safe filename stem (no extension)."""
    cleaned = _ILLEGAL_WIN_CHARS.sub("_", title)
    cleaned = _MULTI_SPACE.sub(" ", cleaned).strip()
    cleaned = cleaned.rstrip(". ").strip()
    if not cleaned:
        return "untitled"
    if cleaned.upper() in _RESERVED_WIN_NAMES:
        return f"_{cleaned}"
    return cleaned


def natural_sort_key(text: str) -> list[tuple[int, int | str]]:
    """Return a type-safe natural sort key ordering numbers numerically."""
    parts: list[tuple[int, int | str]] = []
    for chunk in _DIGIT_SPLIT.split(text.lower()):
        if not chunk:
            continue
        if chunk.isdigit():
            parts.append((0, int(chunk)))
        else:
            parts.append((1, chunk))
    return parts


def _unquote(raw: str) -> str:
    val = raw.strip()
    if len(val) >= 2 and val[0] == '"' and val[-1] == '"':
        try:
            decoded = json.loads(val)
            if isinstance(decoded, str):
                return decoded
        except json.JSONDecodeError:
            return val[1:-1]
    if len(val) >= 2 and val[0] == "'" and val[-1] == "'":
        return val[1:-1].replace("''", "'")
    return val


def _parse_inline_list(val: str) -> list[str]:
    inner = val[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    quote: str | None = None
    escape = False
    for ch in inner:
        if escape:
            buf.append(ch)
            escape = False
            continue
        if ch == "\\" and quote == '"':
            buf.append(ch)
            escape = True
            continue
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in ('"', "'"):
            quote = ch
            buf.append(ch)
        elif ch == ",":
            token = "".join(buf).strip()
            if token:
                items.append(_unquote(token))
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        items.append(_unquote(tail))
    return items


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse leading YAML frontmatter block and return (metadata, body)."""
    normalized = text.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.startswith("---\n"):
        return {}, normalized

    lines = normalized.split("\n")
    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break

    if end_idx == -1:
        return {}, normalized

    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    for line in lines[1:end_idx]:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if current_list_key is not None and stripped.startswith("- "):
            item = _unquote(stripped[2:])
            meta[current_list_key].append(item)
            continue

        if ":" in line:
            key_part, val_part = line.split(":", 1)
            key = key_part.strip()
            val = val_part.strip()
            if not val:
                meta[key] = []
                current_list_key = key
            elif val.startswith("[") and val.endswith("]"):
                meta[key] = _parse_inline_list(val)
                current_list_key = None
            else:
                meta[key] = _unquote(val)
                current_list_key = None

    body = "\n".join(lines[end_idx + 1 :])
    if body.startswith("\n"):
        body = body[1:]
    return meta, body


def render_frontmatter(meta: dict[str, Any], body: str) -> str:
    """Serialize metadata dict and body into UTF-8 YAML frontmatter Markdown."""
    ordered_keys = [k for k in _PREFERRED_KEY_ORDER if k in meta]
    extra_keys = sorted(k for k in meta if k not in _PREFERRED_KEY_ORDER)

    fm_lines = ["---"]
    for key in ordered_keys + extra_keys:
        val = meta[key]
        if val is None or val == "":
            continue
        if isinstance(val, list):
            if not val:
                fm_lines.append(f"{key}: []")
            else:
                fm_lines.append(f"{key}:")
                for item in val:
                    fm_lines.append(f"  - {json.dumps(str(item), ensure_ascii=False)}")
        else:
            fm_lines.append(f"{key}: {json.dumps(str(val), ensure_ascii=False)}")
    fm_lines.append("---")

    clean_body = body.replace("\r\n", "\n").replace("\r", "\n").lstrip("\n")
    if clean_body and not clean_body.endswith("\n"):
        clean_body += "\n"
    return "\n".join(fm_lines) + "\n\n" + clean_body
