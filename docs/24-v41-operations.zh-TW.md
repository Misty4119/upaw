> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4.1.0 操作、遷移與恢復手冊

## CLI 入口

全部命令使用 `python scripts/upaw.py`，並透過 `--workspace <目標工作區>` 指定獨立資料庫。完整工作區的 `.upaw` 必須先明確 `init`；非寫入命令不會偷建資料夾。

| 類別 | 命令 |
|---|---|
| 無狀態 | `version`、`profiles`、`install`（預設 preview）、`capabilities`、`route`、`route-text`、`skills-list` |
| 核心資料 | `init`、`task-create`、`task-show`、`task-transition`、`task-checkpoint`、`task-resume` |
| 工作治理 | `goal-create`、`work-create`、`artifact-add`、`evidence-add`、`review-add`、`decision-add`、`gate`、`finish` |
| 選配 Runtime | `durable-init`、`job-submit`、`jobs`、`job-show`、`worker-once`、`worker-claim`、`worker-heartbeat` |
| 外部效果 | `effect-prepare`、`effect-show`（CLI 不會進行外部派送） |
| 交接 | `capsule-export <task_id>`、`status`、`audit-verify` |

## 升級既有資料

1. 備份整個 `.upaw` 及工作區已完成產物，停止所有寫入程序。
2. v4.0.0 核心 schema 2 可直接讀取；選配 Runtime 要明確執行 `durable-init`。
3. 更舊 schema 1 使用 `migrate`，會建立保留的資料庫備份，並升至 schema 2。之後才可啟用 Runtime。
4. 既有歷史核准不會因升級而自動取得新的 Host 權限，須重驗所有重大外部動作。
5. 更改安裝用 Profile 不等於遷移 SQLite 任務紀錄；請由新 Host 指向有權讀取的原工作區，並審查環境與權限。

## 復原程序

先執行 `doctor`、`status`、`audit-verify`、`task-resume` 或 `resume`，再用 `jobs` 和 `effect-show` 檢查尚未結案項目。`uncertain`、`dispatched` 或過時租約不可直接視為失敗可重試。檢查對應工作樹、檔案摘要、外部供應商狀態及最新決策。若無獨立證據可確認，保留不確定性並進入人工核對。

## 常見情境

- **只想套用工作流：** 打開 `SKILL.md`，不需要初始化。
- **工作區無 Python：** 使用 Portable 交接模板，手動記錄目標／完成條件／證據／阻擋。
- **一個命令需要執行：** 由操作員確認 OS 權限與副作用，使用明確 opt-in；CLI 並不自動升級任何權限。
- **外部 API 回覆遺失：** 保留 `uncertain` 並由可信 Host 對帳，不能用第二次發送來猜測第一次是否成功。
- **想改用其他 Agent：** 交接 Capsule 與有版本的 Artifact，重新檢查所有依賴與權限；不能傳遞原 Host 的隱含核准。
