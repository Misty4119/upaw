# Universal Persistent Agent Workflow（UPAW）

**為 AI Agent 提供一套一致的工作流程框架：依比例規劃、在授權範圍內執行、驗證結果，並安全地跨工作階段延續。**

[產品網站](https://misty4119.github.io/upaw/) · [English](README.md) · [文件索引](docs/README.md) · [快速入門](docs/GETTING_STARTED.md) · [發行版本](https://github.com/Misty4119/upaw/releases)

[![CI](https://github.com/Misty4119/upaw/actions/workflows/ci.yml/badge.svg)](https://github.com/Misty4119/upaw/actions/workflows/ci.yml)
[![Skills.sh](https://skills.sh/b/Misty4119/upaw)](https://skills.sh/Misty4119/upaw)
[![Latest release](https://img.shields.io/github/v/release/Misty4119/upaw)](https://github.com/Misty4119/upaw/releases)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

UPAW 是具有統一工作流程模型的獨立產品，不是互不相關技能的集合。可攜式指令、模組化指南與選用的本機 Runtime 協同運作；宿主平台仍負責實際權限及外部操作。

## 一分鐘開始

使用社群 Skills CLI 將主要技能安裝到專案（需要 Node.js 22.20 以上）：

    npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex

Claude Code 請改用 `-a claude-code`。此 CLI 會安裝可獨立使用的可攜式技能，不會安裝或執行選用的 Python Runtime。其他方式請見[安裝指南](docs/INSTALLATION.md)。

若要讓 Codex 與 Claude Code 在所有專案都能使用，可在指令加入 `--global --agent codex --agent claude-code`。Skills CLI 會選擇各 Host 的全域技能目錄，並提供更新指令。

若要在 Claude Code 安裝完整 27 技能 Plugin（需 Claude Code 2.1.292 以上），請執行：

    claude plugin install upaw --marketplace Misty4119/upaw

Codex CLI 請先新增 Repository Marketplace，再安裝 Plugin：

    codex plugin marketplace add Misty4119/upaw
    codex plugin add upaw@upaw

Gemini CLI 可透過原生技能管理器安裝主技能：

    gemini skills install https://github.com/Misty4119/upaw --path skills/universal-persistent-agent-workflow --scope user

若要從固定版本安裝完整 27 個技能，請看[Gemini CLI 安裝選項](docs/INSTALLATION.md#gemini-cli)。

GitHub Copilot CLI 可安裝主技能（`gh skill` 目前仍是預覽功能）：

    gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3 --agent github-copilot --scope user

VS Code 可透過倉庫 Marketplace 連結安裝；VS Code 會先要求確認：

[在 VS Code 安裝 UPAW](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3DMisty4119%252Fupaw%2523v4.2.3%26plugin%3Dupaw)

每個 Agent Host 請選用一種 UPAW 發行方式；同時安裝獨立主技能和完整 Plugin 會重複載入主流程。

接著直接提出實際任務。簡單工作維持直接處理；較大的工作則會明確整理成果、有限範圍內的行動、證據與適當的停止條件。

## UPAW 提供什麼

- 一套可攜式流程：理解目標、選擇工作強度、執行、檢查結果、適應，以及停止或延續。
- 五種工作強度、十四種任務模式、九種領域設定與 26 個可組合元件技能。
- 證據、復原、協作、工具邊界及受治理的流程改善方式。
- 選用的 Python 3.11+ CLI 與本機 SQLite 記錄；Runtime 不依賴第三方套件。
- GitHub Releases 提供完整原始碼 ZIP、單技能 ZIP、Python wheel／原始碼封裝及 SHA-256 校驗值。

## 選擇安裝方式

| 需求 | 安裝方式 | 內容 |
| --- | --- | --- |
| 將 UPAW 用作 Agent Skill | `npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex` | 可攜式指令、參考資料、資源、授權與來源標註 |
| 讓 Codex 與 Claude Code 在所有專案都能使用 | `npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow --global --agent codex --agent claude-code` | 一次全域安裝，由 CLI 寫入各 Host 的技能目錄 |
| 在 Claude Code 安裝完整 Plugin | `claude plugin install upaw --marketplace Misty4119/upaw` | Repository Marketplace 提供 27 個技能；需 Claude Code 2.1.292 以上 |
| 在 Codex CLI 安裝完整 Plugin | `codex plugin marketplace add Misty4119/upaw`，再執行 `codex plugin add upaw@upaw` | Repository Marketplace 提供 27 個技能 |
| 在 Gemini CLI 安裝主技能 | `gemini skills install https://github.com/Misty4119/upaw --path skills/universal-persistent-agent-workflow --scope user` | Gemini 原生技能安裝器；從 Repository 預設分支取得 |
| 在 Gemini CLI 安裝完整 Extension | `gemini extensions install https://github.com/Misty4119/upaw --ref v4.2.3` | 固定版本的 27 個技能；公開 Gallery 需等自動索引 |
| 在 GitHub Copilot CLI 安裝主技能 | `gh skill install Misty4119/upaw universal-persistent-agent-workflow@v4.2.3 --agent github-copilot --scope user` | 固定版本的主技能；`gh skill` 目前為預覽功能 |
| 在 VS Code 安裝完整 Plugin | [開啟 VS Code 安裝連結](https://vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall%3Fsource%3DMisty4119%252Fupaw%2523v4.2.3%26plugin%3Dupaw) | Repository Marketplace；需 Copilot Agent Host，並由使用者確認安裝 |
| 從發行版本使用本機 CLI | `uvx --from "git+https://github.com/Misty4119/upaw.git@v4.2.3" upaw --help` | Python CLI 與內含的可攜式資源 |
| 檢視或開發框架 | 下載 Complete ZIP 或 Clone 本 Repository | 原始碼、文件、測試、Schema、範例與評估案例 |
| 只使用單一可攜技能 ZIP | 下載 UPAW-v4.2.3-Single-Skill.zip | 單一 Agent Skill、參考資料、資源、授權與來源標註；不含 Runtime |
| 準備 OpenAI 技能套件草稿 | [下載 OpenAI Plugin ZIP](https://github.com/Misty4119/upaw/releases/download/v4.2.3/UPAW-v4.2.3-OpenAI-Plugin.zip) | 根目錄格式，含 27 個技能、清單資料、圖示、隱私及條款；不含 Runtime 或 MCP 伺服器 |

Python 套件可由 GitHub 原始碼與 Release 下載，**目前未發布至 PyPI**。GitHub Copilot CLI 與 VS Code 可直接從 Repository 安裝，並非精選目錄上架。Gemini Gallery 會自動索引；具備 manifest、topic 和 tag 後仍需等待。Claude Code 與 Codex Repository Marketplace 是由 GitHub Repository 提供的自有目錄。OpenAI 開發者身份驗證仍在審查中，UPAW 尚未提交 Plugin 審核；目前不宣稱已上架 Anthropic 官方公開目錄。UPAW 不包含 MCP 伺服器。

## 範例：查看路由建議

在 Python 3.11 以上的原始碼目錄中執行：

    python scripts/upaw.py profiles
    python scripts/upaw.py route-text "Review this API change for correctness and security"

路由器只提供建議，不會授權操作或呼叫工具。選用的本機 Runtime 可用 SQLite 儲存工作記錄，但不會驗證使用者身分，也不提供作業系統層級的沙箱。

## 架構概覽

    使用者目標與宿主政策
              ↓
       UPAW 主技能 ─────── 選用 Python CLI／本機記錄
              ↓
      工作強度 + 任務模式 + 領域指南
              ↓
      經授權的宿主工具或本機操作
              ↓
      驗證成果與外部效果 → 停止或安全交接

宿主提供模型、工具、身分、授權、隔離及排程。UPAW 提供工作流程指引與明確的本機工具。Checkpoint 不等於權限；建議不等於執行；雜湊不等於正確性證明。

## 文件

- [安裝指南](docs/INSTALLATION.md)
- [快速入門](docs/GETTING_STARTED.md)
- [架構與系統邊界](docs/ARCHITECTURE.md)
- [研究與相容性決策](docs/RESEARCH_AND_COMPATIBILITY.md)
- [開發及驗證](docs/DEVELOPMENT.md)
- [發布流程](docs/RELEASING.md)
- [變更紀錄](CHANGELOG.md)
- [安全政策](SECURITY.md)
- [隱私聲明](PRIVACY.md) · [使用條款](TERMS.md)
- [貢獻指南](CONTRIBUTING.md)

## 驗證 Release

從 [GitHub Releases](https://github.com/Misty4119/upaw/releases) 下載檔案，並與該版本的 `SHA256SUMS` 比對。Complete ZIP 內含檔案清單與完整性檢查；它們能確認封裝內容與雜湊一致，但不證明作者身分或行為正確性。

## 授權與來源標註

UPAW 採用 [Apache License 2.0](LICENSE)。專案所有者已確認 UPAW、Evidence-Led Orchestration（ELO）及 Self-Improving Orchestration 原始內容由其創作，並授權本專案採用 Apache-2.0。研究內容以轉述並保留來源方式記錄於[文獻登錄表](research/literature_registry.json)。原始輸入 ZIP 未附獨立授權檔；所有者確認及其範圍記錄於[來源追溯檔](research/input_provenance.json)。未隨附第三方原始碼或論文原文。

## 目前限制

UPAW 不保證跨工作階段自動執行、宿主自動啟用、模型品質、外部效果身分驗證或跨供應商基準結果。選用的本機命令工作者必須指定精確工作 ID 並明確同意，之後仍會沿用目前程序的作業系統權限；這不是沙箱。若需要隔離，請使用真正的宿主沙箱。詳見[安全與權限模型](docs/05-security-authority.md)。
