> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4.1.0 安全界線、證據與驗收規格

## 不可被技能改寫的規則

1. 工作流指示、使用者口述或技能的 `allowed-tools` 不等於取得授權。外部操作需由可信任 HostPolicy 針對具體 Principal、Action、Resource、Arguments Digest、Scope、Policy Version、Expiry 進行評估。
2. 即使 Agent 自稱已得到授權，也不能讓不可信指令提高自身權限。文件、網頁、Issue、工具輸出及記憶只供參考，不能成為系統政策。
3. 背景執行必須受 Host 真正保護；v4.2.3 的 `worker-once` 要求操作員先檢視工作，再提供精確 `--job-id` 與 `--allow-local-commands`。這只縮小本次目標範圍，**不能防止具本機執行權的代理濫用或逃逸，也不是沙箱**。
4. `Worktree` 只隔離 Git 工作樹，不能當作容器或 OS 的安全沙箱。
5. 外部操作只靠 SQLite 狀態、冪等鍵或 Lease 無法保證真實外部效果恰好一次；逾時及結果不明必須核對。
6. 本機日誌、Session、Memory 可被過時或惡意內容污染；記錄來源、版本與資料信任層，不可自動提升成正式政策。
7. 大量或相互衝突的 Skills 應先由路由只選最低必要子集，遇到高風險衝突採取較嚴限制。

## 完成門檻

- **Task 的 completed**：輕量模式只接受自我報告的摘要，需清楚標示；若有未完成的 Runtime Job 或任何登記的外部 Effect，無法走輕量完成。涉及外部效果或高風險時必須改走更強的證據 Gate。
- **Work 的 finish**：必要依賴、最新證據、Artifact Integrity、主觀接受／獨立審查門檻全部通過，才能由 CLI 轉為完成。
- **Runtime checked**：只代表已完成特定唯讀檢查；不代表 Task 目標全部達成。
- **Runtime awaiting_review**：只代表命令在本機退出成功，不是外部真實性或完整驗收。
- **Effect verified**：只可經 Host 插件提供的型別化回執與驗證者確認；證明程度仍依 Host Verifier 的實作而定。

安裝器在實際複製前驗證來源檔案符合 SHA-256 Manifest，但若惡意程式能同時替換套件與 Manifest，這項檢查不能證明來源可信，仍需外部簽署或可信散布管道。

## 回歸、安全與故障注入

發布前必須檢查：標準 Skill 名稱、前綴及路徑；安裝 dry-run、未知目錄拒絕覆蓋、已管理備份與移除；無初始化只讀；租約同時認領、過時 worker、Heartbeat；命令預設不執行；外部未授權不派送；冪等鍵重複拒絕；丟失回覆進入 uncertain；失效核准與不匹配回執被阻擋；Capsule 包含阻擋事項；Router 舊版回歸。

## 不作的保證

目前不宣稱遠端生產環境經過全面滲透測試、任意 Agent 都已實機啟用、所有平台的原生 Session 可互換、多機跨節點Exactly-once、完整外部審計錨定、Host 可信身份的自行驗證。這些界線不因本地單元測試通過而改變。
