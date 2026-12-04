# UPAW Privacy Notice

**Last updated: 2026-12-04**

Universal Persistent Agent Workflow (UPAW) is open-source software published in
the [Misty4119/upaw repository](https://github.com/Misty4119/upaw). The project
does not operate an account system, hosted workflow service, telemetry endpoint,
analytics service, or payment flow. UPAW does not collect, receive, or transmit
user prompts, project files, or workflow state to a UPAW-operated service.

## Local runtime data

The optional Python runtime can write workflow records to a local SQLite
database at `.upaw/state.sqlite` inside the workspace selected by the user.
Records may contain user-supplied goals, task descriptions, summaries, evidence,
file paths, timestamps, and other workflow metadata. The database and related
backups remain under local filesystem control. UPAW has no central retention,
access, or deletion service and does not automatically expire or delete these
local records. The database remains in the workspace until the user or
workspace operator deletes it; separately copied backups remain until each copy
is deleted. Users may delete `.upaw/state.sqlite` and local backups at any time.

Optional local command workers run only when configured and invoked. A child
program may have its own network or data practices and runs with the operating
system permissions of the current process. UPAW is not an operating-system
sandbox.

## Agent hosts, providers, and installation tools

UPAW skills are instructions loaded by a separately selected agent host. That
host, its model/provider, connected tools, and user-configured workers may
process prompts, context, files, or tool results under their own terms and
privacy policies. UPAW does not control those services.

Downloading this repository or a release involves GitHub, which may process
request and account information under [GitHub's Privacy Statement](https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement).
The optional Vercel Skills CLI may send anonymous installation telemetry to
its own service. The CLI documentation says telemetry can include the skill
name, skill files, and a timestamp, and says it does not collect personal or
device information. This telemetry is not operated by UPAW. The CLI documents
`DISABLE_TELEMETRY=1` and `DO_NOT_TRACK=1` as opt-out settings; these affect the
third-party CLI's telemetry behavior, which may change independently of UPAW.
See the [telemetry details](https://www.skills.sh/docs/cli) and
[environment settings](https://github.com/vercel-labs/skills/blob/main/docs/troubleshooting.md).

UPAW itself does not sell products, process payments, or collect payment data.

## Contact

For project questions, use [GitHub Issues](https://github.com/Misty4119/upaw/issues).
For a potential security vulnerability, use [GitHub's private vulnerability
reporting](https://github.com/Misty4119/upaw/security/advisories/new) instead of
posting it in a public issue.

---

## 繁體中文

**最後更新：2026-12-04**

Universal Persistent Agent Workflow（UPAW）是發佈於
[Misty4119/upaw GitHub 專案](https://github.com/Misty4119/upaw)的開源軟體。
專案沒有帳號系統、託管工作流程服務、遙測端點、分析服務或付款流程。
UPAW 不會將使用者提示、專案檔案或工作狀態收集、接收或傳送至 UPAW
營運的服務。

### 本機 Runtime 資料

可選的 Python Runtime 可在使用者選定的工作區中，將工作流程紀錄寫入
`.upaw/state.sqlite` 本機 SQLite 資料庫。紀錄可能包含使用者提供的目標、
任務描述、摘要、證據、檔案路徑、時間戳記及其他工作流程中繼資料。資料庫
及相關備份由本機檔案系統管理。UPAW 沒有中央資料保留、存取或刪除服務，
也不會自動設定本機紀錄的到期日或執行刪除。資料庫會保留在工作區，直到
使用者或工作區管理者刪除；另行複製的備份則會保留到各自被刪除為止。使用者
可隨時刪除 `.upaw/state.sqlite` 及本機備份。

只有在設定並呼叫時，可選的本機命令工作者才會執行。子程序可能有自己的
網路或資料處理方式，並以目前程序的作業系統權限執行。UPAW 不提供作業
系統層級的沙箱。

### Agent 宿主、模型供應者及安裝工具

UPAW 技能是由另外選擇的 Agent 宿主載入的指令。宿主、模型／供應者、連接
的工具及使用者設定的工作者，可能依各自的服務條款及隱私政策處理提示、
上下文、檔案或工具結果；UPAW 不控制這些服務。

下載 GitHub 專案或發行檔時，GitHub 可能依其[隱私聲明](https://docs.github.com/en/site-policy/privacy-policies/github-privacy-statement)
處理請求及帳號資訊。可選的 Vercel Skills CLI 可能將匿名安裝遙測傳送至
其自有服務。CLI 文件指出，遙測可能包含技能名稱、技能檔案及時間戳記，並
聲明不收集個人或裝置資訊；此遙測並非由 UPAW 營運。CLI 文件列出
`DISABLE_TELEMETRY=1` 及 `DO_NOT_TRACK=1` 停用方式。此設定控制第三方 CLI
的遙測行為，可能獨立於 UPAW 而變更。詳見[遙測說明](https://www.skills.sh/docs/cli)
及[環境設定](https://github.com/vercel-labs/skills/blob/main/docs/troubleshooting.md)。

UPAW 本身不銷售產品、不處理付款，也不收集付款資料。

### 聯絡方式

一般專案問題請使用 [GitHub Issues](https://github.com/Misty4119/upaw/issues)。
潛在安全漏洞請使用 [GitHub 私人漏洞通報](https://github.com/Misty4119/upaw/security/advisories/new)，
不要將未修補的漏洞發佈在公開 Issue。
