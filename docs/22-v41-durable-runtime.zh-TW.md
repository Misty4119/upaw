> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4.1.0 選配 Durable Runtime 規格

## 基礎資料庫

核心 SQLite 維持 **schema 2**，與既有 v4.0.0 狀態相容。執行 `durable-init` 在原資料庫新增 runtime schema 1 的 `runtime_jobs`、`runtime_effects`。不會因 CLI 讀取、路由或發現 Skill 而自動初始化。

## Job 契約

`job-submit --file samples/job-file-hash.json` 登記不可變的工作內容、任務對應、允許最大次數。支援：

- `file-sha256`：唯讀、在工作區內追蹤軟連結限制、可於逾期後有界重試。成功後標示 `checked`，不是自動完成整個 Task。
- `local-command`：argv 陣列，**不透過 shell**；自 v4.2.3 起，操作員必須先以 `job-show` 檢查工作，再於 `worker-once` 同時指定精確的 `--job-id` 與 `--allow-local-commands`。命令用當前 OS 身分執行，不是沙箱、也不是遠端授權。精確 ID 只限定本次認領目標，不會驗證操作者或命令可信度。成功執行只產生 `awaiting_review`；失敗、逾時可能產生副作用，逾時與失聯都視為 `uncertain`，不得自動重試。

只有每次呼叫 `worker-once` 才會執行一件工作；這不是常駐 Worker Daemon。自 v4.2.3 起，內建與外部 Worker 若要認領 `local-command`，都必須指定精確的 Job ID 與明確 opt-in。外部程式可透過 Python API 認領、心跳與提交，但必須自行承擔環境隔離和 HostPolicy 接合。

## Lease / Epoch / Fencing

交易性認領設 `owner`、遞增 `epoch`、`lease_until`，其他 Worker 不能同時認領。每次提交必須符合 `job_id + owner + epoch + 尚未過期的 lease`，過時 Worker 無權提交；外部效果不會因資料庫 CAS 自動變成 exactly-once。

Runtime 內建命令的 TTL 長於允許的最大 timeout；外部長任務需使用 `worker-heartbeat`。若進程在命令執行中消失，只有狀態能恢復，不能知道實際外部變更，所以標示不確定。

## Side-effect Outbox 與 Host 對接

`effect-prepare` 先登記帶 `idempotency_key` 的操作意圖；無任何 CLI 命令自動派送外部效果。Python `dispatch_effect(store, effect_id, policy=..., executor=..., verifier=...)` 是正式 Host 插入點：

1. 讀取具體操作與輸入雜湊；HostPolicy 必須提供型別化身份、權限範圍雜湊、政策版本和期限。
2. 再次檢查核准範圍完全匹配操作與尚未逾期。
3. 在資料庫將 prepared 提交為 `dispatched`，記錄到哈希事件鏈。
4. 使用提供的冪等鍵呼叫 Host 的 `executor.dispatch`；透過獨立 verifier 驗證回執。
5. 成功時記錄 `verified`；錯誤、沒有有效回執或進程死亡可能留下 `uncertain` / `dispatched`，**不得無條件重送**。

Host 也可以透過 Python `reconcile_effect(store, effect_id, receipt, verifier=...)`，核對先前已送出但未知結果的操作；只有獨立驗證者接受的回執才能轉為 `verified`，不會重新派送。

此設計提供具體外部操作的可審計交界，但沒有內建遠端 API 或憑證。各供應商是否支援冪等鍵、外部查詢或真實 exactly-once，必須由整合方測試，不能由本套件保證。

## 工作交接

`capsule-export <task_id>` 是唯讀，包含 Task、Route、Checkpoint、工作嘗試／Epoch、外部效果狀態、阻擋與稽核摘要。移轉至另一 Host 前必須重新驗證工作樹、證據、外部效果與權限。Capsule 不移轉身份認證或操作許可。

## 安全性與隱私

自 v4.2.3 起，本機命令的 stdout/stderr 直接丟棄，不讀入記憶體，也不保存雜湊、大小或原文；請透過獨立唯讀檢查驗收結果。對外 Effect 記錄操作摘要與 ID，不應放入憑證或敏感 payload。SQLite 本地哈希鏈僅能偵測普通內容篡改，對擁有檔案控制權的惡意程序不具外部不可竄改保證。
