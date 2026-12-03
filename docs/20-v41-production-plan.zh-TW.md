> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4.1.0 正式製作計畫與完成標準

## 製作目的

保留 v4.0.0 的自適應路由、26 項技能、治理規則、證據驗收及 SQLite 狀態核心，同時修正封裝、提供跨宿主安裝入口，新增明確啟用的單機可靠執行擴充。任意宿主只要能讀取文字，就能採 Portable 模式使用核心流程；實際執行能力依環境分級，不虛構授權。

## 分階段交付

| 階段 | 實作內容 | 完成標準 |
|---|---|---|
| A. 基線 | 原版路由、狀態與測試保留 | 原 83 個單元測試及 44 個路由案例無功能性退化（版本斷言升級） |
| B. 規範 | 根技能及 26 個子技能目錄與 frontmatter 一致 | 靜態名稱、路徑、metadata、catalog/manifest 全通過 |
| C. 可攜 | 通用核心、平台 Profile、安裝／預覽／備份／解除安裝 | 未取得 `--apply` 不會修改目標；拒絕覆蓋非 UPAW 檔案 |
| D. 可執行 | SQLite 擴充、任務佇列、Lease／Epoch／Heartbeat | 舊 Worker 無法在租約過期後提交，命令需操作員明確選擇 |
| E. 外部效果 | 意圖儲存、派送邊界、Host 授權與可信收據 | 未知／失敗回執不可自動重播；未經可信 Host 不派送 |
| F. 交接 | Task Capsule、原有 Task Checkpoint、驗證阻擋 | 結果不明、缺乏證據、租約進行中標示阻擋 |
| G. 發行 | 自動測試、套件清單、SHA-256、完整 ZIP | 封裝內檔案驗證通過，回報實測與未驗證範圍 |

## 核心產品規則

1. 核心不能依賴任何指定代理、模型或 IDE；Python 擴充必須可選。
2. 風險與流程強度互相獨立；Direct/Lite 不被要求初始化狀態庫。
3. Host 使用者及工具權限不能由模型自行授權；權限檢查需針對具體操作。
4. 不確定外部效果須停下來核對，不得只因逾時就重試。
5. 工作完成必須保留證據及其限制；Command 成功退出不能直接讓 Task 完成。
6. 變更對外互動、命令執行、密鑰管理、沙箱政策應明確揭露無法保證之處。
7. 相容 Profile 表示安裝候選路徑，非任何平台的自動化測試聲明。

## 發行決策

- **列入 v4.1.0：** 標準技能包、自適應 Router、狀態與驗收、安裝器、Capability Report、選配單機 Runtime、最低限度的 Host-effect API、Capsule 交接、安全測試。
- **保留為未來擴展：** 多節點共識、外部佇列、跨組織權限、多平台全面原生 SDK 適配、全域長期向量記憶、能無限制改寫正式技能的自動演化。
- **明確不宣稱：** 所有封閉平台都已實機認證、外部 exactly-once、主機沙箱、不可竄改的外部稽核日誌、獨立核實的生產權限。

## 維護規則

任何新增技能都要通過：名稱規範、路由／觸發衝突檢查、最小權限、保留既有契約、文檔與測試更新。任何新增宿主適配器，都要通過路徑發現、權限、版本、工具回傳、取消／失敗及恢復測試後，才能升級相容性等級。
