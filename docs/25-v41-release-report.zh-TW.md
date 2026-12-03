> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4.1.0 發行報告與能力聲明

## 發行型態

獨立 ZIP 技能包，含完整 `SKILL.md`、26 個子技能、路由與治理文件、示例 JSON、Python 3.11+ 標準庫 CLI、選配 SQLite Durable Runtime、跨宿主安裝 Profile、Schema、單元與回歸測試，以及 SHA-256 套件清單。

## 已提供的功能

- Portable Skill：不需 Python 即可讀取的流程、風險、驗收與交接規則。
- Assisted State：SQLite 核心 schema 2、五級路由、Task/Work/Evidence/Decision/Checkpoint，以及審查 Gate。
- Optional Runtime：新增 extension schema 1，單機認領／租約／Epoch／Heartbeat、唯讀檔案檢查、明確 opt-in 命令執行、外部 Effect API、只讀 Capsule。
- Packaging：所有宣告名稱對齊目錄，保留穩定 catalog id；安裝器預設 dry-run，替換保留備份，卸載採隔離保留。

## 本地驗證基線（2026-11-06）

- 原始版本的 83 項單元測試均保留（唯一版本字串斷言隨版本更新）。
- v4.1.0 新增 27 項單元測試；合計 110 項，覆蓋執行、租約、失效 Worker、權限、回執、對帳、安裝與安全路徑。
- 固定 Router 回歸 44 項。
- 封裝驗證器核對每個 SKILL.md 的命名、metadata、catalog、完整 manifest 雜湊與 JSON 範例。

## 驗證與限制

請以壓縮檔中的 `tests/`、`evals/`、`MANIFEST.json` 和發行驗證器輸出為實際證據。所有平台 Profile 均為候選位置，沒有任何平台因列入 Profile 而自動取得端到端相容性認證。

目前的 Runtime 是**單次工作的本地執行能力**，不是常駐背景 Worker Server、通用遠端工具執行器、OS 沙箱或全功能 Agent 模型調用器。具有外部副作用的操作需要第三方 Host 正式接合 Python Protocol；沒有 Host 時僅能記錄意圖。SQLite 的本機狀態不能證明真實世界操作的 exactly-once。正式大規模生產部署前需要在目標環境進行專門測試與授權審查。

## 發行檢查命令

```bash
python scripts/build_release.py
PYTHONPATH=src python -m unittest discover -s tests -q
python scripts/run_v4_evals.py
python scripts/validate_package.py
```

如檔案被修改，請重新建構 Manifest 與 ZIP，再執行驗證。任何未重新執行的測試不得被宣稱已通過。
