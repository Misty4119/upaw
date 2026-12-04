# Universal Persistent Agent Workflow（UPAW）

**為 AI Agent 提供一致的工作流程：依比例規劃、在宿主授權範圍內行動、驗證結果，並安全延續工作。**

[產品網站](https://misty4119.github.io/upaw/) · [English](README.md) · [文件索引](docs/README.md) · [發行版本](https://github.com/Misty4119/upaw/releases)

[![CI](https://github.com/Misty4119/upaw/actions/workflows/ci.yml/badge.svg)](https://github.com/Misty4119/upaw/actions/workflows/ci.yml)
[![Skills.sh](https://skills.sh/b/Misty4119/upaw)](https://skills.sh/Misty4119/upaw)
[![Latest release](https://img.shields.io/github/v/release/Misty4119/upaw)](https://github.com/Misty4119/upaw/releases)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache--2.0-blue.svg)](LICENSE)

<p>
  <a href="docs/INSTALLATION.md"><img alt="開始使用" src="https://img.shields.io/badge/開始使用-安裝_UPAW-5147E8?style=for-the-badge"></a>
  <a href="https://misty4119.github.io/upaw/#overview"><img alt="觀看 15 秒工作流程導覽" src="https://img.shields.io/badge/觀看-15秒工作流程導覽-00A98D?style=for-the-badge"></a>
</p>

UPAW 是具有統一工作流程的獨立框架，不是互不相關技能的集合。可攜式主技能、專項元件、選用 Python 工具與本機記錄彼此協作；實際工具與權限仍由 Agent 宿主平台控制。

## 安裝主技能

使用 Node.js 22.20 以上版本，將 UPAW 安裝至目前專案：

```sh
npx skills add https://github.com/Misty4119/upaw/tree/v4.2.3/skills/universal-persistent-agent-workflow -a codex
```

若使用 Claude Code，將 `-a codex` 改為 `-a claude-code`。此方式安裝可獨立使用的主技能，不會安裝選用的 Python Runtime。

[選擇其他宿主或安裝完整 Plugin →](docs/INSTALLATION.md)

## 工作流程

日常小任務保持直接處理；風險或不確定性提高時，UPAW 會依序整理成果、工作強度、授權行動、證據與下一步。

![UPAW 工作流程：確認成果、依風險調整投入、在宿主授權內行動、檢查證據並留下下一步。](site/assets/upaw-workflow-diagram.zh-TW.png)

宿主提供模型、工具、身分、授權與隔離。UPAW 提供工作流程指引與選用的本機工具。建議不會自行執行操作；Checkpoint 不是權限或沙箱。

安裝後可交給 Agent 一個具體成果，例如：「檢查這項 API 變更的正確性與安全性。」再依自己的要求檢視宿主 Agent 提出的計畫、授權操作與驗證證據。

## UPAW 提供什麼

- 一套可攜式工作流程，涵蓋理解目標、調整投入、執行、驗證，以及停止或延續。
- 五種工作強度、十四種任務模式、九種領域設定，以及主技能之外的 26 個可組合元件技能。
- 證據、復原、協作、工具邊界與受治理的流程改善方法。
- 選用的 Python 3.11+ CLI 與本機 SQLite 記錄；Runtime 不依賴第三方套件。

工作流程路由器只提供建議，不會授權操作或呼叫工具。UPAW 不保證工作階段之間持續在背景執行，也不保證模型品質或外部操作已完成驗證。

## 安裝方式與下載

UPAW 支援社群 Skills CLI、由 Repository 提供的 Claude Code／Codex Plugin、Gemini CLI 技能與 Extension、GitHub Copilot CLI 技能，以及 VS Code Marketplace 安裝連結。各宿主的支援與預覽狀態可能不同。完整指南列有經驗證的指令、版本固定方式、更新步驟與手動安裝方法。

| 需求 | 說明 |
| --- | --- |
| 安裝可攜式主技能 | [Skills CLI 指南](docs/INSTALLATION.md#skills-cli) |
| 安裝原生 Plugin 或技能 | [各宿主安裝方式](docs/INSTALLATION.md) |
| 使用選用的本機 Python CLI | [Runtime 安裝](docs/INSTALLATION.md#python-runtime) |
| 下載 ZIP、wheel 或原始碼封裝 | [GitHub 最新 Release](https://github.com/Misty4119/upaw/releases/latest) |
| 檢視、開發或驗證 UPAW | [開發指南](docs/DEVELOPMENT.md) |

UPAW 尚未發布到 PyPI。各目錄上架與審查狀態列於安裝指南；可直接安裝不代表已通過供應商目錄審核。

## 隱私與安全邊界

UPAW 沒有託管服務，也不會收集或傳送工作流程記錄。選用 Runtime 會將記錄保存在本機；宿主 Agent 負責管理工具與外部服務的存取權限。詳見[安全政策](SECURITY.md)與[隱私說明](PRIVACY.md)。

## 驗證 Release

從 [GitHub Releases](https://github.com/Misty4119/upaw/releases) 下載檔案，並與對應的 `SHA256SUMS` 比對。Complete ZIP 也包含檔案清單與完整性檢查；這些只確認封裝內容，不證明作者身分或執行行為正確。

## 授權與來源標註

UPAW 採用 [Apache License 2.0](LICENSE)。專案作者已確認 UPAW、Evidence-Led Orchestration（ELO）與 Self-Improving Orchestration 原始材料由其創作並授權使用 Apache-2.0。研究內容以改寫方式整理，並在[文獻索引](research/literature_registry.json)中標註來源。原始輸入 ZIP 沒有附獨立授權檔；作者確認內容及其限制記錄於[來源追溯檔](research/input_provenance.json)。Repository 未附第三方程式碼或論文原文。
