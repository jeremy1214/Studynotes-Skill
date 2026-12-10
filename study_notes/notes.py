"""Non-destructive Markdown note saving with YAML frontmatter and conflict modes."""

from __future__ import annotations

from datetime import date
from pathlib import Path

from study_notes.frontmatter import (
    parse_frontmatter,
    render_frontmatter,
    sanitize_filename,
)

TYPE_DIRS: dict[str, str] = {
    "chapter": "chapters",
    "problem": "problems",
    "cheatsheet": "cheatsheets",
}

_VALID_CONFLICTS = {"append", "new", "overwrite"}


def _merge_tags(existing: list[str], incoming: list[str]) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for tag in existing + incoming:
        cleaned = tag.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            merged.append(cleaned)
    return merged


def _next_unique_path(path: Path) -> Path:
    stem = path.stem
    suffix = path.suffix
    parent = path.parent
    counter = 2
    while True:
        candidate = parent / f"{stem}-{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def save_note(
    vault_path: Path,
    semester: str,
    course: str,
    note_type: str,
    title: str,
    body: str,
    chapter: str = "",
    tags: list[str] | None = None,
    source_conversation_id: str = "",
    on_conflict: str = "append",
    today: str | None = None,
) -> Path:
    """Save a study note into the Obsidian Vault with non-destructive conflict handling."""
    if note_type not in TYPE_DIRS:
        raise ValueError(f"Unsupported note_type: {note_type!r}. Expected one of {sorted(TYPE_DIRS)}.")
    if on_conflict not in _VALID_CONFLICTS:
        raise ValueError(f"Unsupported on_conflict: {on_conflict!r}. Expected one of {sorted(_VALID_CONFLICTS)}.")
    if not semester.strip() or not course.strip() or not title.strip():
        raise ValueError("semester, course, and title must be non-empty.")

    date_str = today or date.today().isoformat()
    incoming_tags = _merge_tags([], tags or [])
    body = body.lstrip("\ufeff")

    target_dir = (
        Path(vault_path)
        / sanitize_filename(semester)
        / sanitize_filename(course)
        / TYPE_DIRS[note_type]
    )
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / f"{sanitize_filename(title)}.md"

    new_meta: dict[str, str | list[str]] = {
        "title": title.strip(),
        "semester": semester.strip(),
        "course": course.strip(),
        "type": note_type,
        "chapter": chapter.strip(),
        "tags": incoming_tags,
        "created": date_str,
        "updated": date_str,
        "source_conversation_id": source_conversation_id.strip(),
    }

    if target_path.exists():
        if on_conflict == "new":
            target_path = _next_unique_path(target_path)
            content = render_frontmatter(new_meta, body)
        elif on_conflict == "overwrite":
            content = render_frontmatter(new_meta, body)
        else:  # append
            existing_text = target_path.read_text(encoding="utf-8-sig", errors="replace")
            existing_meta, existing_body = parse_frontmatter(existing_text)
            merged_meta = dict(existing_meta)
            merged_meta.setdefault("title", title.strip())
            merged_meta.setdefault("semester", semester.strip())
            merged_meta.setdefault("course", course.strip())
            merged_meta.setdefault("type", note_type)
            if chapter.strip():
                merged_meta["chapter"] = chapter.strip()
            existing_tags = existing_meta.get("tags", [])
            if isinstance(existing_tags, str):
                existing_tags = [existing_tags]
            merged_meta["tags"] = _merge_tags(list(existing_tags), incoming_tags)
            merged_meta["created"] = str(existing_meta.get("created") or date_str)
            merged_meta["updated"] = date_str
            if source_conversation_id.strip() and not existing_meta.get("source_conversation_id"):
                merged_meta["source_conversation_id"] = source_conversation_id.strip()

            base_body = existing_body.rstrip("\n")
            addition = body.strip()
            combined_body = f"{base_body}\n\n## 補充 ({date_str})\n\n{addition}\n" if base_body else f"{addition}\n"
            content = render_frontmatter(merged_meta, combined_body)
    else:
        content = render_frontmatter(new_meta, body)

    target_path.write_text(content, encoding="utf-8", newline="\n")
    return target_path
