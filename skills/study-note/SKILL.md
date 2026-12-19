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

- **Text + KaTeX LaTeX (`$...$` inline, `$$...$$` display) + Mermaid diagrams (` ```mermaid `) + ASCII/Unicode schematics (` ```text `)** only (no binary image copying).
- **Obsidian Callouts** for fast exam scanning:
  - `> [!abstract] 核心觀念`
  - `> [!note] 關鍵公式`
  - `> [!tip] 解題套路`
  - `> [!warning] 易錯點`
  - `> [!example]- 解題步驟（點開看詳解）` (collapsed by default for `problem` notes so the user can self-test before expanding)
- **Internal links**: use `[[wikilinks]]` (escape pipes as `[[Note\|Alias]]` inside Markdown tables).
- **No YAML frontmatter in the body file**: the CLI generates and merges YAML frontmatter automatically.

### Obsidian KaTeX & Markdown Table Safety Rules

- **Every `\left` and `\right` MUST be immediately followed by a valid delimiter** (`.`, `(`, `)`, `[`, `]`, `\{`, `\}`, `\lvert`, `\rvert`, `\vert`, `\lVert`, `\rVert`). Never write bare `\left` or `\right` directly before `_`, `^`, space, or text (e.g., `\right_0^\infty` breaks KaTeX; always write `\left. e^{-st}f(t) \right\rvert_0^\infty`).
- **Never write bare `|` or `\|` inside LaTeX math in Markdown tables:** Markdown parses bare `|` as a table column separator, while `\|` renders as a *double* vertical bar ($\Vert$) in KaTeX instead of a single bar. Use zero-pipe LaTeX commands instead (safe in both tables and regular text):
  - **Evaluation bar (定積分求值):** `\left. F(t) \right\rvert_0^\infty` or `\Big\rvert_0^\infty` (never `\right_0^\infty`, `\right|_0^\infty`, or `\right\|_0^\infty`)
  - **Absolute value / magnitude:** `\lvert f(t) \rvert` or `\vert Z(s) \vert` (never `|f(t)|` or `\|f(t)\|`)
  - **Norm / double bar:** `\lVert x \rVert` or `\Vert` (never `||x||` or `\|x\|`)
  - **Conditional probability / set-builder:** `P(A \mid B)`, `\{x \mid x > 0\}` (never `|`)
  - **Parallel circuits:** `R_C \parallel r_o` (never `||`)

## Exhaustive Explanation Standard (鉅細靡遺講解)

Write every note so a student reviewing months later can understand the complete reasoning **from the note alone**, without reopening the chat. Distill out chat filler, greetings, tool logs, and unverified dead ends — never compress away the reasoning itself.

Every note MUST include these depth layers wherever formulas, rules, or derivations appear:

1. **First-Principles & Intuition (為什麼):** For every rule, transformation, or method, explain *why* it holds physically or mathematically (e.g., superposition makes DC sources AC ground; differential operator annihilation explains why duplicated terms vanish).
2. **Symbol & Assumption Glossary:** For every introduced formula, define every symbol, its physical/mathematical meaning, typical values/units when relevant, and explicit validity conditions/assumptions (never leave cells as unexplained `—`).
3. **Line-by-Line Derivations:** Show every intermediate algebraic, KVL/KCL, or calculus step (e.g., product rule expansion, substitution, factoring) with a brief inline note of *which rule or identity* is applied at each step. Never jump directly from setup to final expression.
4. **Cause-and-Effect & Limiting Cases:** Explain how changing key parameters shifts system behavior (e.g., feedback loops, trade-offs, extreme limits such as $R_E \to 0$ or $g_m R_E \gg 1$).
5. **Verification / Sanity Check:** For `problem` notes and major derivations, finish with an explicit check (plugging initial/boundary conditions back in, checking units/dimensions, or verifying limiting behavior).

## Visual-First Representation (圖像化呈現)

Whenever a concept has structure, flow, branching, feedback, topology, or comparison, **visualize it instead of relying on prose alone**. Every note MUST include at least one diagram; complex `chapter` or `problem` notes should include a dedicated visual for each distinct mechanism, topology, or decision rule.

### Concept-to-Visual Mapping

| Content Pattern (Observable Predicate) | Required Visual Format |
| :--- | :--- |
| Multi-step workflow, derivation pipeline, or decision/branching rule | Mermaid `flowchart TD` or `flowchart LR` |
| Feedback loop, causal cycle, or operating-mode transitions | Mermaid `flowchart LR` (cycle) or `stateDiagram-v2` |
| Time-ordered interactions, handshakes, or call sequences | Mermaid `sequenceDiagram` |
| Concept taxonomy or chapter knowledge map | Mermaid `mindmap` |
| Quantitative curve, trend, or response shape | Mermaid `xychart-beta` |
| Circuit topology, equivalent model, memory layout, or spatial/geometric sketch | Fenced ` ```text ` ASCII/Unicode schematic with labeled nodes, currents, and polarities |
| Formula/symbol glossary, design trade-offs, or wrong-vs-right pitfall comparison | Structured Markdown table (every cell explicitly filled or explained) |

### Obsidian Visual Safety Rules

- **Quote Mermaid flowchart/diagram labels with special characters:** Always wrap labels containing `:`, `()`, `[]`, `{}`, `,`, or math symbols in double quotes inside an explicit node ID and shape — e.g. `B["1. DC 分析<br/>求 Q-point (I_C, V_CE)"]`.
- **Mermaid `mindmap` delimiter safety (CRITICAL):** In `mindmap`, half-width `()`, `[]`, `{}` are parsed as **node shape delimiters** (`(...)` rounded, `((...))` circle, `[...]` square, `{{...}}` hexagon, `)(` cloud) — leaving them in bare text causes either a parse error (`n(k-1)+1 空指標`, `ee[j] 正向 max`, `(h(x)+i)%b`) or silent text truncation (`Insert 上浮 O(log n)` eats `Insert 上浮 O` as the hidden `NODE_ID` and renders only `log n`).
  - **Rule:** Whenever a `mindmap` node contains ANY half-width `(`, `)`, `[`, `]`, `{`, `}` (complexity `O(n log n)` / `Ω(n log n)`, math `n(k-1)+1` / `2^(i-1)` / `(h(x)+i)%b`, array index `ee[j]`, or notes `DFS (Stack/遞迴)`), write it with an **explicit ASCII `nodeId` + shape + double quotes**: `id["..."]` or `id("...")`.
  - **Never** write bare quotes (`"O(n)"`) or a shape without a `nodeId` (`["O(n)"]`) in `mindmap` — both fail to parse.
  - **Frameless nodes** are valid only when the line contains **zero** half-width `()`, `[]`, `{}` (use full-width `（）` for plain annotations if you want no box):
    ```mermaid
    mindmap
      root(("資料結構考前重點"))
        Heap
          h1["Insert 上浮 O(log n)"]
          h2["Build Heap O(n)"]
        Tree
          t1["k-ary Tree: n(k-1)+1 空指標"]
          t2["第 i 層最多 2^(i-1) 節點"]
        Graph
          DFS（Stack / 遞迴）
          g1["正向 ee[j] 取 max"]
        Hashing
          x1["Linear Probing: (h(x)+i)%b"]
    ```
- **No raw LaTeX inside Mermaid:** Use plain Unicode (`r_π`, `β`, `Δ`, `≈`, `→`, `≥`) and `<br/>` line breaks inside Mermaid labels so Obsidian renders cleanly.
- **Keep diagrams focused:** Aim for 4–12 nodes per diagram; split complex topics into multiple focused diagrams rather than one crowded graph.
- **Verify ASCII schematic node isolation:** When drawing circuits or 2-port models in ASCII/Unicode, never join electrically separate nodes on the same horizontal wire (e.g., keep Base input and Collector output as separate upper branches with Emitter on the lower common bus).

## Structural Blueprints by `--type`

- **`chapter` (章節重點):** `> [!abstract] 核心觀念` → Overall concept/workflow diagram (Mermaid) → Deep-dive sections (intuition + symbol/assumption table + topology/mechanism visuals + line-by-line derivations + cause-and-effect/limiting cases) → Complete comparison table → `> [!warning] 易錯點`.
- **`problem` (錯題與解題):** Problem statement → `> [!abstract] 核心觀念` → Pattern/decision flowchart (Mermaid) showing how to recognize the trap and choose the right method → Wrong-vs-Right pitfall analysis (table + `> [!warning] 易錯點` explaining *why* the wrong attempt fails) → `> [!note] 關鍵公式` & `> [!tip] 解題套路` → Collapsed `> [!example]- 解題步驟（點開看詳解）` with line-by-line steps + explicit Verification/Sanity Check.
- **`cheatsheet` (考前總整理):** High-level decision tree / map (Mermaid) → Formula + symbol + validity-condition tables → Comparison & high-frequency trap tables.

## Workflow 1: Save Notes from Current Conversation

1. **Distill noise, expand reasoning:** Remove greetings, filler, tool outputs, and wrong dead-end attempts (except intentional "Wrong vs. Right" pitfall analyses in `problem` notes). Apply the **Exhaustive Explanation Standard**, **Visual-First Representation**, and matching **Structural Blueprint** above.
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
