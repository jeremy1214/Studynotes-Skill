# Study Notes (`noterManager` / Antigravity Plugin)

一個零第三方執行依賴的 **Antigravity Plugin** 與 Python CLI 工具，用於將學習對話整理成結構化的 Obsidian Flavored Markdown 筆記、自動重建各科目錄（MOC）與總覽頁，並支援從本機 Antigravity 對話紀錄匯出乾淨的問答草稿。

## 功能特色

- **開箱即用的 Antigravity Plugin**：內建 `/study-note` Skill，裝進 `~/.gemini/config/plugins/` 即可在任意對話中直接歸檔筆記或遷移歷史對話。
- **非破壞性寫入筆記**：支援 `append`（預設，自動合併標籤與附加 `## 補充` 區塊）、`new`（自動遞增檔名如 `-2`）與 `overwrite` 三種衝突策略。
- **自動重建 MOC 索引**：掃描整個 Vault 的 Markdown 筆記，以自然排序產生各科目的 `_Index.md` 與根目錄的 `Home.md`，並自動清理空課程殘留的自動索引檔。
- **零依賴 YAML Frontmatter**：純標準函式庫實作 Frontmatter 解析/序列化與跨平台安全檔名淨化。
- **Antigravity 對話紀錄匯出**：可依關鍵字搜尋本機 Antigravity 對話，並將指定對話擷取為乾淨的 User/Assistant Markdown 草稿（自動還原被截斷的長訊息）。

## 環境需求

- **Python 3.10+**（執行期僅使用 Python 標準函式庫，無需額外安裝套件）
- **Obsidian**（開啟產生的 Vault 資料夾即可瀏覽筆記）

## 安裝為 Antigravity Plugin

將整個 repository 複製（或下載解壓）到 Antigravity 的全域 plugins 目錄：

- **Windows (PowerShell)**：
  ```powershell
  git clone <repo-url> "$env:USERPROFILE\.gemini\config\plugins\study-notes"
  ```
- **macOS / Linux**：
  ```bash
  git clone <repo-url> ~/.gemini/config/plugins/study-notes
  ```

安裝完成後，Antigravity 會在下一個對話輪次自動載入 `study-notes` Plugin 與 `/study-note` Skill。

### 首次使用

直接在新對話中輸入 `/study-note`（或說「幫我存筆記」）：
- 若尚未設定 Vault 路徑，Agent 會先詢問你想存放筆記的位置（預設為 `~/StudyNotes`），並自動執行初始化。
- 也可以先手動初始化自己的 Obsidian Vault：
  ```bash
  python run_cli.py init --vault "/path/to/your/StudyNotes"
  ```

執行 `init` 後會建立：
- 指定目錄下的 `Home.md`（讀書筆記總覽）
- `Obsidian_Setup_Guide.md`（Obsidian 快速上手與美化指南）
- Plugin 根目錄下的 `config.json`（記錄你的 `vault_path`，已列入 `.gitignore`）

> 若已存在上述檔案且想強制覆寫，可加上 `--force`。

## Vault 路徑解析優先順序

所有需要讀取 Vault 的指令皆依以下優先順序決定路徑：

1. CLI 參數 `--vault <PATH>`
2. 環境變數 `STUDY_NOTES_VAULT`
3. 設定檔 `config.json` 中的 `vault_path`（可用 `--config <PATH>` 指定其他設定檔）
4. 跨平台預設值：`~/StudyNotes`（`Path.home() / "StudyNotes"`）

也可參考 [`config.example.json`](config.example.json) 複製為 `config.json` 後自行修改路徑：

```json
{
  "vault_path": "/path/to/your/StudyNotes"
}
```

## CLI 指令參考

可使用 `python <plugin-root>/run_cli.py <command>`（macOS / Linux 若無 `python` 請改用 `python3`，支援任意工作目錄呼叫）或在專案根目錄執行 `python -m study_notes <command>`。

### `init` — 初始化 Vault 與設定檔

```bash
python run_cli.py init [--vault PATH] [--config PATH] [--force]
```

### `save` — 儲存筆記並重建索引

```bash
python run_cli.py save \
  --semester "大二上" \
  --course "電子學1" \
  --type chapter \
  --title "BJT 小訊號模型" \
  --chapter "Ch05" \
  --tags "BJT,小訊號,期中考" \
  --on-conflict append \
  --content-file draft.md
```

常用參數說明：

| 參數 | 必填 | 說明 |
| --- | --- | --- |
| `--semester` | 是 | 學期名稱（例如 `大二上`、`2026-Fall`） |
| `--course` | 是 | 科目名稱（例如 `電子學1`） |
| `--type` | 是 | 筆記類型：`chapter`（章節重點）、`problem`（錯題與解題）、`cheatsheet`（考前總整理） |
| `--title` | 是 | 筆記標題（也會作為檔名，並自動淨化非法字元） |
| `--content-file` | 是 | UTF-8 Markdown 內文檔路徑；傳入 `-` 可從標準輸入（stdin）讀取 |
| `--chapter` | 否 | 章節標籤（例如 `Ch05`），用於目錄排序與顯示 |
| `--tags` | 否 | 逗號分隔的標籤清單 |
| `--source-id` | 否 | 來源 Antigravity 對話 ID |
| `--on-conflict` | 否 | 同名檔案處理方式：`append`（預設）、`new`、`overwrite` |
| `--vault` / `--config` | 否 | 覆寫 Vault 路徑或設定檔位置 |

### `rebuild-index` — 手動重建所有索引

若手動在 Obsidian 內新增、修改或刪除筆記，可執行此指令同步更新所有 `_Index.md` 與 `Home.md`：

```bash
python run_cli.py rebuild-index [--vault PATH] [--config PATH]
```

### `export-history` — 瀏覽與匯出 Antigravity 對話紀錄

列出本機對話（預設掃描 `~/.gemini/antigravity/brain`）：

```bash
python run_cli.py export-history list [--query KEYWORD] [--limit 50] [--brain-dir PATH]
```

將指定對話匯出為 Markdown 草稿（省略 `--out` 時輸出到 stdout）：

```bash
python run_cli.py export-history extract <CONV_ID> [--out draft.md] [--brain-dir PATH]
```

## Obsidian Vault 目錄結構

執行 `init` 與 `save` 後，Vault 會自動維護如下結構：

```text
<Vault>/
├── Home.md                        # 全庫總覽（自動產生）
├── Obsidian_Setup_Guide.md        # Obsidian 使用指南
└── <學期>/
    └── <科目>/
        ├── _Index.md              # 該科目錄 MOC（自動產生）
        ├── chapters/              # --type chapter
        ├── problems/              # --type problem
        └── cheatsheets/           # --type cheatsheet
```

每篇由 `save` 產生的筆記都會自動帶上 YAML Frontmatter：

```yaml
---
title: "BJT 小訊號模型"
semester: "大二上"
course: "電子學1"
type: "chapter"
chapter: "Ch05"
tags:
  - "BJT"
  - "小訊號"
created: "2026-12-12"
updated: "2026-12-12"
source_conversation_id: "<optional-id>"
---
```

## 專案結構

```text
study-notes/
├── plugin.json               # Antigravity Plugin manifest
├── LICENSE                   # MIT License
├── README.md                 # 安裝與使用說明
├── config.example.json       # Vault 設定範本
├── run_cli.py                # 跨目錄零安裝 CLI 入口
├── skills/
│   └── study-note/
│       └── SKILL.md          # /study-note Skill 定義
├── study_notes/
│   ├── __init__.py           # 套件版本資訊
│   ├── __main__.py           # 支援 python -m study_notes
│   ├── cli.py                # argparse 指令定義與進入點
│   ├── config.py             # Vault 路徑解析與初始化
│   ├── frontmatter.py        # YAML Frontmatter 解析/序列化、檔名淨化、自然排序
│   ├── notes.py              # 非破壞性筆記寫入與衝突處理
│   ├── indexer.py            # _Index.md 與 Home.md 索引重建器
│   └── history.py            # Antigravity 對話紀錄掃描與草稿擷取
└── tests/                    # 單元與打包驗證測試套件
```

## 測試

使用內建 `unittest`（零依賴）或 `pytest` 皆可執行完整測試：

```bash
python -m unittest discover -s tests -v
```

## 授權

本專案採用 [MIT License](LICENSE) 授權。
