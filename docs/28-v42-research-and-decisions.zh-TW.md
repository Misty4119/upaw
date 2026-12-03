# UPAW v4.2.0：研究依據、修正與設計決策

研究查核日：**2026-12-03**。本文件把「來源支持的主張」、「UPAW 的工程推論」與「本版已執行的驗證」分開。外部論文的實驗沒有在本次發布中重現；來源中的改善幅度不能直接當作 UPAW 的改善幅度。詳細查核範圍、證據定位及版本記錄保存於 [研究來源登錄](../research/literature_registry.json)。

## 三個原始套件的整合方式

| 來源套件 | 保留或吸收的價值 | 本版的處理 |
|---|---|---|
| Universal Persistent Agent Workflow v4.1.0 | 狀態、路由、證據驗收、恢復、選配 runtime | 保留既有核心與識別碼，修正驗收及取消邊界 |
| Evidence-Led Orchestration v1.0.0 | 不確定性導向選題、真實委派、方法獨立性、研究收斂 | 整合進既有階層及按需參考文件，不再載入第二個協調器 |
| Self-Improving Orchestration v1.0.0 | 三層改進分類、預測對照觀察、經驗作用域、規則淘汰 | 接合候選技能治理及明確初始化的本機經驗紀錄 |

這是概念與實作的整合，沒有宣稱三者直接合併便會提高模型能力。新版包含使用所需的指令、程式與參考內容，不依賴原始 ZIP。原始檔名與完整性識別由 [輸入來源紀錄](../research/input_provenance.json) 保留。

## 本輪核實後的修正

1. **CRSI 有正式的原始研究。**前次對話表示尚無足夠正式來源，這點應修正。版本化原文為 [Self-Improvement Memory Enables Continual Recursive Self-Improvement v2](https://arxiv.org/abs/2611.18856v2)。研究中的 CRSI 指在相容的基準或策略模型變更後，延續 harness 最佳化。
2. **SIM 的使用者是 harness 最佳化器。**它保存為何修改、預期與實際結果，不等於把所有心得直接注入完成任務的 policy。三層「成果／方法／評估」是本套件的操作分類，不是該論文已證明的無限制遞迴能力。
3. **實際任務模式是 14 種。**先前對話改稱 15 種是誤算；本版依程式、schema 和目錄實際內容保留 14 種，另有 9 種領域與 26 個子技能。
4. **研究數值必須綁定版本。**SkillsBench v1、v4 與即時排行榜的任務庫和結果不同；RRSI 論文與專案頁也有數值差異。本版用版本化概念支持設計，沒有把不同版本的數據混成一個成效宣稱。
5. **發表日期也需要區分。**技能評估綜述的正式 ACL Anthology 記錄是 2026 年 10 月；先前對話的 6 月日期不作為正式出版日期。未能直接核對的供應鏈研究不列為本版已查核的主要依據。

## 經查核的主要來源

下列日期是指定論文版本或文章的日期；持續更新的官方規格以查核日為準。表中只摘要支持本版決策的部分，不能替代閱讀全文。

| ID／來源 | 版本、日期與查核範圍 | 對本版的設計含意與限制 |
|---|---|---|
| R01 [Self-Improvement Memory Enables Continual Recursive Self-Improvement](https://arxiv.org/abs/2611.18856v2) | v2，2026-11-29；摘要、全文方法及限制 | 分開最佳化器經驗與任務記憶，保存已採用但預測失敗的嘗試。重複實驗集中於編碼，不能宣稱跨所有領域可靠轉移。 |
| R02 [Demystifying the Autoresearch Harness](https://arxiv.org/abs/2611.28244v1) | v1，2026-11-20；原始摘要 | 保留可重新取回的實驗紀錄，允許停用無效經驗。特定基準的平均結果不代表罕用安全規則都該刪除。 |
| R03 [RRSI: Regularized Recursive Self-Improvement of Agent Harnesses](https://arxiv.org/abs/2609.24972v3) | v3，2026-10-04；原始摘要及作者頁 | 控制候選改動與實驗預算，允許批判、簡化和剪枝。不同頁面的數值不混用，改善仍須在本套件重新量測。 |
| R04 [Harness Continual Learning](https://arxiv.org/abs/2608.19013v2) | v2，2026-09-30；原始摘要及作者頁 | 將候選產生、評估與正式採用分開，加入舊能力保留及回滾。這不是任意線上自我修改的有效性證明。 |
| R05 [Are Self-Evolving Agents Continual Learners?](https://arxiv.org/abs/2610.25858v1) | v1，2026-10-19；原始摘要 | 類似問題可能需要互斥工作流，故明確記錄專案／模型／領域作用域。相似度不等於適用性或授權。 |
| R06 [SkillsBench](https://arxiv.org/abs/2602.12670v4) | v4，2026-06-14；版本化摘要及專案記錄 | 比較有技能與無技能基線，保留簡單任務的負向觸發案例。精簡模組的觀察不是「永遠最多三個技能」的規則。 |
| R07 [Towards a science of scaling agent systems](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) | 2026-01-28；第一方完整文章 | 依可分解性、共享狀態、順序依賴與成本選協作形式。特定測試中多代理損害循序任務，不能用代理數表示品質。 |
| R08 [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657v3) | v3，2025-10-26；原始摘要 | 將所有權、交接、目標對齊、驗證與停止納入測試。失敗分類有助覆蓋，不能直接證明已消除所有協作風險。 |
| R09 [Agent Skills specification](https://agentskills.io/specification) | 官方動態規格，查核 2026-12-03；格式及漸進載入段落 | 檢查名稱、frontmatter、本機連結與精簡入口。格式有效不代表宿主自動發現、啟用或權限成立。 |
| R10 [Demystifying evals for AI agents](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) | 2026-01-09；評分、重複試驗及回歸段落 | 分開結果、軌跡與重複可靠性，測試正負案例。LLM 評審需要校準；程式測試只能確認指定條件。 |
| R11 [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) | 2025-09-29；第一方文章 | 管理目標、狀態、證據及檢索內容，壓縮後仍保留原始記錄指標。大上下文不等於正確取回所有資訊。 |
| R12 [From Untrusted Input to Trusted Memory](https://arxiv.org/abs/2606.04329v2) | v2，2026-06-18；原始摘要 | 保留記憶來源信任層，禁止把外部指令升格為政策。來源標籤或提示詞本身不能保證防止記憶污染。 |
| R13 [Skills Are Not Islands](https://arxiv.org/abs/2607.01136v1) | v1，2026-07-01；原始摘要 | 列出技能、套件及服務依賴，保存來源與內容清單。雜湊不代表可信作者，也不取代傳遞依賴審查。 |
| R14 [Securing persistent agents like OpenClaw at OpenAI](https://developers.openai.com/blog/securing-persistent-agents-like-openclaw-at-openai) | 2026-11-12；第一方控制邊界段落 | 身分、網路及隔離由可信宿主執行，與可編輯 harness 分開。SQLite 和 worktree 不能充當 OS 沙箱。 |
| R15 [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) | 2026-09-11；第一方文章 | 減少重複指令、矛盾觸發與無必要前置閱讀，允許淘汰舊模型補償規則。供應商建議不等於所有模型的共同效果。 |
| R16 [Agent Skill Evaluation and Evolution: Frameworks and Benchmarks](https://aclanthology.org/2026.findings-emnlp.1427/) | EMNLP Findings，2026-10；官方出版頁及摘要 | 分清執行回饋、軌跡蒸餾、壓縮與訓練等方法；明示本版真正實作的部分。綜述本身不是對 UPAW 的驗證。 |

## 協定進展與社群工程線索

這些資料補充實作邊界，證據層級與受控論文實驗不同：

| 來源 | 已查核內容 | 本版決策 |
|---|---|---|
| [MCP ext-skills 官方專案](https://github.com/modelcontextprotocol/ext-skills) | README 將 SEP-2640 標為 Final，但擴充本身仍為 Beta，對應 MCP base 2026-07-28 | 保留為宿主整合的後續方向；本版沒有附 MCP skills server，也不宣稱目前任意 client 相容 |
| [Claude Code issue #100813](https://github.com/anthropics/claude-code/issues/100813)，2026-10-09 | 使用者回報介面可見技能，但模型執行時未取得；本次未重現 | 分開「檔案存在／介面列出」與「實際載入／使用」，安裝完成不能取代啟用證據 |
| [Claude Code issue #85138](https://github.com/anthropics/claude-code/issues/85138)，2026-08-09 | 使用者回報壓縮上下文後沿用過時參數，造成非預期 push；本次未重現 | 交接必須核對最新意圖、目標及狀態，不把舊工具呼叫當成現在的執行授權 |

Issue 是可追查的個別使用者經驗，不代表已確認所有版本或使用者都有相同問題。它們適合轉化為回歸情境與待重現線索，不作為供應商全面可靠性評分。

## 從研究到本版功能的決策

### 採用的工程設計

- **單一框架、按需資源。**沿用 S0–S6 與既有路由識別碼，把三包的重複規範集中整理。保留五級工作強度，但不把強度當成權限或風險等級。
- **可查看的策略。**記錄替代方案、反例、決策理由、剩餘未知與下一個有界行動；策略紀錄不混用成正式驗收或發布核准。
- **真實、適量的協作。**判斷任務是否可獨立進行、是否有共享寫入、能力快照是否過期，以及是否有資源與停止條件。程式提供建議及契約檢查，真正派送仍由宿主執行。
- **有作用域的改進記憶。**新建紀錄保持不可變，審查追加而不覆寫；預設排除未審、需修正、停用與過期項目。檢索輸出保持資料性質，不自動成為當前代理指令。
- **固定評估與保留能力。**成對紀錄比較保留 evaluator 身分、未執行試驗、未見任務、歷史能力與安全否決條件。分析器只處理輸入資料，不自行產生可信模型實驗。
- **具體發布形式。**完整來源供開發與執行；單入口 ZIP 供有限制的技能匯入；中英文可攜文件供純文字宿主。三者用途分明，沒有把列出平台名稱當作相容性認證。

### 保留為待驗證假設的內容

本版沒有把語意檢索、全自動 prompt 搜尋、動態跨模型選擇、模型權重更新、無限制遞迴、持續背景最佳化或自動正式發布做成已完成能力。現有詞彙與英文核心是工程選擇，不宣稱已證明勝過繁體中文或其他命名。

完整檢查程序、兩次有限 smoke test 與尚未執行的行為評估，見 [評估與發布說明](30-v42-evaluation-and-release.zh-TW.md)；具體結果以 [發布報告](VERIFICATION.md) 為準。

## 仍然需要的後續研究

下一輪應優先量測：最新模型不使用技能時的原生基線；舊版與精簡新版的成對效果；模型或宿主更新後的退化；多代理是否實際改善該類任務；經驗檢索的隔離與適用性；，以及中文、英文與混合指令下的行為差異。只有觀察到可重現的收益，才能把候選做法提升成更普遍的預設。

這次研究的停止條件是：取得足以決定 v4.2 範圍的已查核來源、把重要反證與限制寫入設計，並完成可測試的本機實作。它不代表已找到所有前沿內容，也不代表所有外部研究已獨立重現。
