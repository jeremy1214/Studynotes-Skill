# Study Notes — Antigravity `/study-note` 讀書筆記 Skill

一個零第三方執行依賴的 **Antigravity Plugin** 與 Python CLI 工具。安裝後，只要在 Antigravity 對話中輸入 `/study-note`，就能把學習討論、公式推導、錯題與考前重點自動整理成結構化、圖像化的 **Obsidian Flavored Markdown** 筆記，並同步更新各科目錄（MOC）與總覽頁；同時支援搜尋與遷移過去的本機 Antigravity 學習對話。

## 功能特色

- **開箱即用的 `/study-note` Skill**：裝進 `~/.gemini/config/plugins/` 後，在任意對話中輸入 `/study-note` 或說「幫我存筆記」即可歸檔。
- **三種考前導向模板**：內建 `chapter`（章節重點）、`problem`（錯題自測，含預設摺疊詳解）與 `cheatsheet`（考前總整理）三種結構。
- **鉅細靡遺講解 + 圖像化呈現**：自動濾除對話雜訊，保留第一性原理、符號與假設表、逐行推導、極限分析與驗算；並搭配 Mermaid 流程圖 / 心智圖 / 狀態圖與 ASCII 電路/結構圖，內建 Obsidian KaTeX 與表格語法安全防呆。
- **非破壞性寫入筆記**：支援 `append`（預設，自動合併標籤並附加 `## 補充` 區塊，不會覆蓋你在 Obsidian 手動加的圖片或筆記）、`new`（自動遞增檔名如 `-2`）與 `overwrite` 三種衝突策略。
- **自動重建 MOC 索引**：掃描整個 Vault 的 Markdown 筆記，以自然排序產生各科目的 `_Index.md` 與根目錄的 `Home.md`，並自動清理空課程殘留的自動索引檔。
- **本機歷史對話遷移**：可依關鍵字搜尋本機 Antigravity 對話紀錄，擷取為乾淨的 User/Assistant Markdown 草稿（自動還原被截斷的長訊息），再整理歸檔成筆記。

## 環境需求

- **Antigravity**（使用 `/study-note` Skill）
- **Python 3.10+**（執行期僅使用 Python 標準函式庫，無需額外安裝套件）
- **Obsidian**（開啟產生的 Vault 資料夾瀏覽與複習筆記）

## 快速開始（3 步驟上手）

### 步驟 1：安裝為 Antigravity Plugin

將整個 repository 複製到 Antigravity 的全域 plugins 目錄：

- **Windows (PowerShell)**：
  ```powershell
  git clone https://github.com/jeremy1214/Studynotes-Skill.git "$env:USERPROFILE\.gemini\config\plugins\study-notes"
  ```
- **macOS / Linux**：
  ```bash
  git clone https://github.com/jeremy1214/Studynotes-Skill.git ~/.gemini/config/plugins/study-notes
  ```

> 若你是直接下載 ZIP，請解壓後將整個資料夾重新命名為 `study-notes` 並放到上述 `plugins` 目錄內（確保裡面直接有 `plugin.json` 與 `skills/study-note/SKILL.md`）。

安裝完成後，開啟一個新的 Antigravity 對話即可自動載入 `study-notes` Plugin 與 `/study-note` Skill。

日後要更新到最新版本，在該資料夾執行 `git pull` 即可：

```bash
git -C ~/.gemini/config/plugins/study-notes pull
```

### 步驟 2：首次使用與初始化 Vault

直接在新對話中輸入 `/study-note`（或說「幫我存筆記」）：
- 若尚未設定 Vault 路徑，Agent 會先詢問你想存放筆記的位置（預設為 `~/StudyNotes`），並自動完成初始化。
- 如果你想先手動初始化自己的 Obsidian Vault，也可以直接執行：
  ```bash
  python ~/.gemini/config/plugins/study-notes/run_cli.py init --vault "/path/to/your/StudyNotes"
  ```

初始化後會建立：
- 指定目錄下的 `Home.md`（讀書筆記總覽）
- `Obsidian_Setup_Guide.md`（Obsidian 快速上手、推薦主題與快捷鍵指南）
- Plugin 根目錄下的 `config.json`（記錄你的 `vault_path`，已列入 `.gitignore`）

> 若已存在上述檔案且想強制覆寫，可加上 `--force`。

### 步驟 3：在 Obsidian 開啟筆記庫

1. 打開 **Obsidian**，選擇 **Open folder as vault（以資料夾作為保管庫開啟）**。
2. 選擇你在步驟 2 設定的 Vault 資料夾（預設為 `~/StudyNotes`）。
3. 打開根目錄的 `Home.md` 即可看到所有學期與科目的入口；第一次使用也可先閱讀 `Obsidian_Setup_Guide.md` 套用推薦主題（如 `Minimal`、`Border`）與考前複習快捷鍵。

## 常用對話範例

在學習完一個段落、解完一道題目，或想整理過去的對話時，可以直接這樣對 Antigravity 說：

| 使用情境 | 對話範例 |
| --- | --- |
| **整理章節重點 (`chapter`)** | `/study-note 把剛才討論的 BJT 小訊號分析整理成大二上電子學1的 Ch05 重點筆記` |
| **建立錯題自測筆記 (`problem`)** | `/study-note 把剛才這題 Quiz 3 Q2 做成錯題筆記，解題步驟摺疊起來讓我考前自測` |
| **製作考前總整理 (`cheatsheet`)** | `/study-note 幫我把這次期中考的拉普拉斯轉換公式、適用條件與常見陷阱整理成 cheatsheet` |
| **補充既有筆記（不覆蓋）** | `/study-note 把剛才的 Early effect 推導補充到原本的 BJT 小訊號分析筆記` |
| **遷移過去的學習對話** | `/study-note 搜尋我過去關於「微分方程」的 Antigravity 對話，幫我整理成 Obsidian 筆記` |

> **小提示**：在指令中主動帶出「學期、科目、章節或筆記類型」會最精準；如果省略，Agent 也會先從對話上下文自動推斷，真的無法判斷時才會向你確認。

## 三種筆記類型與 Vault 結構

| 類型 (`--type`) | 存放資料夾 | 適合用途與內建結構 |
| --- | --- | --- |
| `chapter` | `chapters/` | **章節重點**：核心觀念 Callout → 整體觀念/流程 Mermaid 圖 → 直覺原理、符號與假設表、逐行推導、極限分析 → 比較表 → 易錯點 |
| `problem` | `problems/` | **錯題與解題**：題目敘述 → 核心觀念 → 題型判斷流程圖 → 「錯誤 vs 正確」陷阱對照表 → 關鍵公式與套路 → **預設摺疊的逐行詳解與驗算 (`> [!example]-`)** |
| `cheatsheet` | `cheatsheets/` | **考前總整理**：解題決策樹 / 知識地圖 → 公式與適用條件總表 → 比較與高頻陷阱表 |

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

## Vault 路徑設定與優先順序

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

## 進階用法：CLI 指令參考

除了透過 `/study-note` 讓 Agent 自動執行，也可以手動呼叫 CLI。可使用 `python <plugin-root>/run_cli.py <command>`（macOS / Linux 若無 `python` 請改用 `python3`，支援任意工作目錄呼叫）或在專案根目錄執行 `python -m study_notes <command>`。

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

若手動在 Obsidian 內新增、改名或刪除筆記，可執行此指令同步更新所有 `_Index.md` 與 `Home.md`：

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

## 常見問題（FAQ）

- **輸入 `/study-note` 沒反應或找不到 Skill？**
  1. 確認安裝路徑是 `~/.gemini/config/plugins/study-notes`（Windows 為 `%USERPROFILE%\.gemini\config\plugins\study-notes`），且該資料夾內直接包含 `plugin.json` 與 `skills/study-note/SKILL.md`（不要多包一層資料夾）。
  2. 開啟一個**新的對話**讓 Antigravity 重新載入 Plugin。
  3. 確認終端機可以正常執行 Python 3.10+（`python --version` 或 `python3 --version`）。
- **想更換 Obsidian Vault 路徑怎麼辦？**
  直接修改 plugin 目錄下的 `config.json` 中的 `vault_path`，或重新執行 `python run_cli.py init --vault "<新路徑>" --force`（也可設定環境變數 `STUDY_NOTES_VAULT`）。
- **我在 Obsidian 裡自己貼了圖片或寫了筆記，下次存同名筆記會被蓋掉嗎？**
  不會。預設衝突策略為 `append`，會將新內容附加在原檔文末的 `## 補充` 區塊並自動合併標籤，除非你明確要求 Agent 覆寫整篇筆記。
- **在 Obsidian 手動改名、移動或刪除筆記後，目錄沒同步怎麼辦？**
  在對話中請 Agent 幫忙重建索引，或手動執行 `python run_cli.py rebuild-index`，即可重新掃描整個 Vault 並更新所有 `_Index.md` 與 `Home.md`。
- **macOS / Linux 出現 `python: command not found`？**
  將指令中的 `python` 改為 `python3` 即可。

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
