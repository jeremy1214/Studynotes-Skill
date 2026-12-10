"""Command-line interface for Study Notes Obsidian Workflow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from study_notes.config import init_vault, resolve_vault_path
from study_notes.history import DEFAULT_BRAIN_DIR, extract_conversation, list_conversations
from study_notes.indexer import rebuild_index
from study_notes.notes import save_note


def _ensure_utf8_stdio() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except OSError:
                pass


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="study_notes",
        description="Manage Obsidian study notes, MOC indices, and Antigravity history exports.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize the Obsidian Vault and config.json")
    p_init.add_argument("--vault", default=None, help="Vault directory path")
    p_init.add_argument("--config", default=None, help="Path to config.json")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing guide/config/Home")

    p_save = sub.add_parser("save", help="Save a study note and rebuild Vault indices")
    p_save.add_argument("--vault", default=None, help="Vault directory path")
    p_save.add_argument("--config", default=None, help="Path to config.json")
    p_save.add_argument("--semester", required=True, help="Semester name, e.g. 大二上")
    p_save.add_argument("--course", required=True, help="Course name, e.g. 電子學1")
    p_save.add_argument(
        "--type",
        dest="note_type",
        required=True,
        choices=["chapter", "problem", "cheatsheet"],
        help="Note category",
    )
    p_save.add_argument("--title", required=True, help="Note title")
    p_save.add_argument("--chapter", default="", help="Optional chapter label, e.g. Ch05")
    p_save.add_argument("--tags", default="", help="Comma-separated tags")
    p_save.add_argument("--source-id", default="", help="Source Antigravity conversation ID")
    p_save.add_argument(
        "--on-conflict",
        default="append",
        choices=["append", "new", "overwrite"],
        help="Conflict handling policy (default: append)",
    )
    p_save.add_argument(
        "--content-file",
        required=True,
        help="Path to UTF-8 Markdown body file, or '-' to read from stdin",
    )

    p_rebuild = sub.add_parser("rebuild-index", help="Rebuild all course _Index.md and Home.md")
    p_rebuild.add_argument("--vault", default=None, help="Vault directory path")
    p_rebuild.add_argument("--config", default=None, help="Path to config.json")

    p_hist = sub.add_parser("export-history", help="List or extract Antigravity study conversations")
    hist_sub = p_hist.add_subparsers(dest="history_cmd", required=True)

    p_hlist = hist_sub.add_parser("list", help="List local conversations")
    p_hlist.add_argument("--brain-dir", default=str(DEFAULT_BRAIN_DIR), help="Antigravity brain directory")
    p_hlist.add_argument("--query", default="", help="Case-insensitive keyword filter")
    p_hlist.add_argument("--limit", type=int, default=50, help="Maximum conversations to display")

    p_hextract = hist_sub.add_parser("extract", help="Extract a conversation to a clean Markdown draft")
    p_hextract.add_argument("conv_id", help="Conversation ID to extract")
    p_hextract.add_argument("--brain-dir", default=str(DEFAULT_BRAIN_DIR), help="Antigravity brain directory")
    p_hextract.add_argument("--out", default="", help="Optional output file path (prints to stdout if omitted)")

    return parser


def main(argv: list[str] | None = None) -> int:
    _ensure_utf8_stdio()
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "init":
        cfg_path = Path(args.config) if args.config else None
        vault = resolve_vault_path(args.vault, cfg_path)
        created = init_vault(vault, config_path=cfg_path, force=args.force)
        print(json.dumps({k: str(v) for k, v in created.items()}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "save":
        cfg_path = Path(args.config) if args.config else None
        vault = resolve_vault_path(args.vault, cfg_path)
        if args.content_file == "-":
            body = sys.stdin.read().lstrip("\ufeff")
        else:
            body = Path(args.content_file).read_text(encoding="utf-8-sig")

        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        saved_path = save_note(
            vault_path=vault,
            semester=args.semester,
            course=args.course,
            note_type=args.note_type,
            title=args.title,
            body=body,
            chapter=args.chapter,
            tags=tags,
            source_conversation_id=args.source_id,
            on_conflict=args.on_conflict,
        )
        stats = rebuild_index(vault)
        print(
            json.dumps(
                {"saved_path": str(saved_path), "index_stats": stats},
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.command == "rebuild-index":
        cfg_path = Path(args.config) if args.config else None
        vault = resolve_vault_path(args.vault, cfg_path)
        stats = rebuild_index(vault)
        print(json.dumps({"vault": str(vault), "index_stats": stats}, ensure_ascii=False, indent=2))
        return 0

    if args.command == "export-history":
        brain_dir = Path(args.brain_dir)
        if args.history_cmd == "list":
            items = list_conversations(brain_dir=brain_dir, query=args.query, limit=args.limit)
            for item in items:
                print(f"[{item['date']}] ({item['id']}) ({item['messages']} msgs) {item['preview']}")
            return 0
        if args.history_cmd == "extract":
            draft = extract_conversation(args.conv_id, brain_dir=brain_dir)
            if args.out:
                out_path = Path(args.out)
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_text(draft, encoding="utf-8", newline="\n")
                print(json.dumps({"extracted_to": str(out_path)}, ensure_ascii=False))
            else:
                print(draft, end="")
            return 0

    return 1
