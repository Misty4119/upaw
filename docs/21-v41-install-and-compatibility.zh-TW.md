> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# UPAW v4.1.0 跨宿主安裝與相容性指南

## 三種使用環境

**Portable：** 直接提供 `SKILL.md`、需要時的 `modes/`、`patterns/`、`profiles/` 與 `skills/`。完全不依賴 Python；只保留人類可閱讀的任務、證據與交接契約。**Assisted：** 使用標準庫 CLI、SQLite、Git／檔案工具，僅在明確獲准時初始化與寫入。**Durable：** 操作員明確啟用 runtime schema 1；受控本機 Worker 可執行唯讀檔案檢查，命令與外部操作有各自的安全邊界。

## Profile 安裝

`python scripts/upaw.py profiles` 列出候選路徑。使用 `install --target /path/to/project --profile <id>` 預覽；加 `--apply` 才會複製完整技能包。未知平台選 `generic`，產生標準單一目錄供宿主手動開啟。執行 `--apply` 前會核對包內 Manifest 的檔案雜湊與完整性；Manifest **不是數位簽章**，來源真實性仍須由使用者或可信供應鏈確認。已管理安裝只能以 `--replace --apply` 取代，原目錄保留成側邊備份。`uninstall --apply` 僅將受管理安裝搬至保留目錄，非破壞刪除。

### 需在實際宿主驗證的項目

- 是否真的搜尋指定技能路徑；是否需要手動啟用；是否只載入 description 或整份內容。
- 是否支援多個 SKILL.md、巢狀技能、規則衝突解決及技能版本資訊。
- CLI 是否可用、工作目錄是否存在、跨會話是否能重新找到 `.upaw` 狀態。
- 外部權限由誰驗證，以及可否取得可信的操作回執。
- 原生 Session Resume、任務續接、雲端同步與 IDE 行為不可由 Profile 名稱推定。

## 探測與分級

`python scripts/upaw.py --workspace /path/to/project capabilities --profile generic` 只能輸出本機可觀察到的 Python、Git、工作區及狀態庫事實；不會聲稱安全沙箱、MCP、網路權限或原生技能啟動已經有效。

相容性按六個獨立面向記錄：**封裝符合性、技能發現、規則語義、可用工具執行、工作恢復、可信權限執行**。任何一項沒有實測，標為「未驗證」，不可用單一「支援」標籤取代。

## 格式相容性原則

- 根目錄為 `universal-persistent-agent-workflow/`，frontmatter `name` 同名。
- 子技能宣告為 `upaw-*`，每個子目錄名稱與 `name` 完全一致。
- 版本在 `metadata.version`，catalog 以穩定 `id` 查找但 paths 使用正式目錄名稱。
- 每個安裝 Copy 自成一份完整技能包，不要求網路下載其他依賴。
- 若宿主只有文字提示輸入，採用 Generic Fallback，不伪稱原生 Skills 整合。
