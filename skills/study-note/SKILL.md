---
name: study-note
description: Use when the user invokes /study-note or asks to save study notes, organize exam notes into Obsidian, or migrate past Antigravity study conversations.
---

# Study Note Archiver (`/study-note`)

Distill study discussions (lecture summaries, derivations, homework/quiz problems, exam cheatsheets) into clean Obsidian Flavored Markdown notes and archive them into the user's Obsidian Vault while keeping every course `_Index.md` and `Home.md` automatically in sync.

## Locating the Bundled CLI

This skill ships inside the `study-notes` plugin. Resolve `<plugin-root>` as two directories above this `SKILL.md` file (`../../run_cli.py` relative to this skill's directory), and invoke it through Python (`python` on Windows/standard setups, or `python3` if needed on macOS/Linux):

```text
python "<plugin-root>/run_cli.py" <subcommand> ...
```

Never hardcode a machine-specific path; always resolve `<plugin-root>` from this `SKILL.md`'s actual path.

## First-Run Vault Setup

Before running `save` for the first time, check whether a Vault is configured (any of: user provided `--vault`, `STUDY_NOTES_VAULT` environment variable is set, or `<plugin-root>/config.json` exists).

If none is configured yet:
1. Ask the user where they want their Obsidian Vault stored (suggest `~/StudyNotes` as the default).
2. Run (using `BypassSandbox: true` when writing outside the active workspace):
   ```text
   python "<plugin-root>/run_cli.py" init --vault "<vault-path>"
   ```
   This creates the Vault directory, `Home.md`, `Obsidian_Setup_Guide.md`, and `<plugin-root>/config.json`.

## Obsidian Markdown Style Guidelines

If an `obsidian-markdown` skill is installed in this environment, you may also consult it; otherwise follow these self-contained rules:

- **Text + KaTeX LaTeX (`$...$` inline, `$$...$$` display) + Mermaid diagrams (` ```mermaid `)** only (no binary image copying).
- **Obsidian Callouts** for fast exam scanning:
  - `> [!abstract] 核心觀念`
  - `> [!note] 關鍵公式`
  - `> [!tip] 解題套路`
  - `> [!warning] 易錯點`
  - `> [!example]- 解題步驟（點開看詳解）` (collapsed by default for `problem` notes so the user can self-test before expanding)
- **Internal links**: use `[[wikilinks]]` (escape pipes as `[[Note\|Alias]]` inside Markdown tables).
- **No YAML frontmatter in the body file**: the CLI generates and merges YAML frontmatter automatically.

## Workflow 1: Save Notes from Current Conversation

1. **Distill, never dump raw chat:** Remove greetings, filler, tool outputs, and wrong dead-end attempts. Keep only verified concepts, formulas, step-by-step derivations, and pitfalls.
2. **Infer metadata from context** (ask the user only if genuinely ambiguous):
   - `--semester`: e.g. `大二上` or `2026-Fall`
   - `--course`: e.g. `電子學1`, `微分方程`, `Linear Algebra`
   - `--type`: `chapter` (章節重點) | `problem` (錯題與解題) | `cheatsheet` (考前總整理)
   - `--title`: concise, descriptive title (e.g. `Ch05 BJT 小訊號分析重點`, `Quiz 3 Q2 共閘與輸出電阻`)
   - `--chapter`: optional chapter label (e.g. `Ch05`)
   - `--tags`: comma-separated valid Obsidian tags (e.g. `BJT,小訊號,期中考`)
   - `--source-id`: current conversation ID when available
3. **Write body to a UTF-8 scratch file** (without YAML frontmatter).
4. **Save via the CLI** (when writing outside the active workspace, run with `BypassSandbox: true` if required by the sandbox):
   ```text
   python "<plugin-root>/run_cli.py" save --semester "大二上" --course "電子學1" --type "chapter" --title "Ch05 BJT 小訊號分析重點" --chapter "Ch05" --tags "BJT,小訊號" --source-id "<conversation-id>" --content-file "<path-to-body.md>"
   ```
   - Default conflict mode is `--on-conflict append` (never destroys manual Obsidian edits). Only pass `--on-conflict overwrite` if the user explicitly asks to replace the whole note.
5. **Confirm to the user:** Report the exact saved `.md` file path (as a clickable link) and confirm that `<course>/_Index.md` and `Home.md` were updated.

## Workflow 2: Migrate Past Study Conversations

1. **List matching conversations:**
   ```text
   python "<plugin-root>/run_cli.py" export-history list --query "電子學" --limit 30
   ```
2. **Extract a clean Q&A draft (strips system messages, thinking, and tool calls):**
   ```text
   python "<plugin-root>/run_cli.py" export-history extract "<conversation-id>" --out "<scratch-dir>/draft.md"
   ```
3. **Read the draft, distill into clean Obsidian Markdown (following Workflow 1), and save** with `--source-id "<conversation-id>"`.
