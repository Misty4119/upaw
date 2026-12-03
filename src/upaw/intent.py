"""Conservative bilingual rule-of-thumb task intake; never grants permission.

Useful for the first *advisory* classification of natural-language prompts. This
is NOT an LLM, verified intent parser, safety classifier, or authorization tool.
"""
from __future__ import annotations
from .routing import choose

_PATTERNS = (
    ("incident", ("故障事故", "緊急事故", "service outage", "incident response", "停機")),
    ("migrate", ("migration", "migrate", "遷移", "搬遷資料", "資料庫升級")),
    ("recover", ("recovery", "recover", "resume", "恢復", "續接", "接續任務")),
    ("experiment", ("實驗", "hypothesis", "experiment", "randomized trial", "重複性實驗")),
    ("research", ("論文", "research", "literature", "深度研究", "文獻", "資料蒐集")),
    ("audit", ("audit", "稽核", "審計", "code review", "審查安全")),
    ("debug", ("debug", "bug", "除錯", "偵錯", "修復錯誤", "測試失敗")),
    ("monitor", ("monitor", "監控", "定期檢查", "notify me when", "持續追蹤")),
    ("creative", ("設計海報", "產生圖片", "寫作", "文案", "illustration", "poster", "storyboard", "剪輯影片")),
    ("data", ("dataset", "data analysis", "資料分析", "統計分析", "資料清理", "spreadsheet")),
    ("build", ("開發網站", "建立網站", "開發系統", "build app", "create a website", "implement feature", "製作程式", "新增功能")),
    ("patch", ("修改", "修正", "小修", "typo", "patch", "update readme", "refactor", "調整")),
    ("explore", ("探索", "比較方案", "brainstorm", "explore", "有哪些方式")),
)


def _has(text: str, needles: tuple[str, ...]) -> bool:
    return any(x in text for x in needles)


def intake(text: str) -> dict:
    """Return advisory signals with transparent matched cues; never infer authorization."""
    if not isinstance(text, str) or not text.strip() or len(text) > 20000:
        raise ValueError("Text must contain 1..20000 characters")
    lower = text.casefold()
    pattern = "answer"
    matched = []
    for key, needles in _PATTERNS:
        cues=[x for x in needles if x in lower]
        if cues:
            pattern=key
            matched=cues[:3]
            break
    domain = "general"
    domains = (
        ("science", ("科學", "實驗室", "hypothesis", "實驗", "reproducibility")),
        ("media", ("影片", "字幕", "剪輯", "video", "ffmpeg", "渲染")),
        ("engineering", ("程式", "bug", "code", "website", "網站", "repo", "git", "api", "函式")),
        ("research", ("論文", "研究", "paper", "文獻", "source")),
        ("data", ("資料分析", "dataset", "spreadsheet", "excel", "csv")),
        ("operations", ("部署", "server", "production", "伺服器", "金流")),
        ("writing", ("文案", "寫信", "文章", "memo", "essay")),
        ("business", ("營運", "銷售", "商業", "business")),
    )
    for key, needles in domains:
        if _has(lower, needles):
            domain=key
            break
    major = _has(lower,("大型", "跨服務", "大型專案", "全系統", "multi-service", "multi-year", "enterprise-wide"))
    complex_cue = _has(lower,("複雜", "深度", "完整研究", "長期", "跨團隊", "comprehensive", "complex", "long-running"))
    # Unknown unless explicit clues, and these are *not* trusted risk classifications.
    risk = "unknown"
    external = False
    if _has(lower,("付款", "支付", "轉帳", "匯款", "payment", "transfer funds", "生產資料刪除", "delete production database", "刪除正式資料庫")):
        risk, external = "critical", True
    elif _has(lower,("正式部署", "部署到正式", "push to production", "deploy to production", "刪除資料", "刪除帳號", "寄出郵件", "send email", "git push", "publish publicly")) or (
        _has(lower,("正式環境", "production", "客戶資料", "金流設定", "資料庫", "database")) and
        _has(lower,("修改", "更改", "變更", "刪除", "部署", "update", "change", "delete", "drop", "migrate"))
    ):
        risk, external = "high", True
    elif _has(lower,("密碼", "個資", "機密資料", "secret", "credentials", "private key", "sensitive")):
        risk = "high"
    steps=20 if major else 10 if complex_cue else 3 if pattern in ("build", "research", "experiment", "migrate", "incident") else 1
    signals = {"pattern":pattern,"domain":domain,"risk":risk,"steps":steps,
               "uncertainty": 2 if major or complex_cue else 1 if pattern in ("research","experiment") else 0,
               "dependencies": 2 if major else 1 if complex_cue else 0,
               "spans_sessions": major or _has(lower,("長期", "持續幾週", "數個月", "跨工作階段", "multiple sessions")),
               "external_systems":2 if major else 0,
               "verification_demand":2 if pattern in ("research", "experiment", "audit") else 1 if pattern in ("debug", "build", "migrate") else 0,
               "external_side_effect":external,
               "scope_authorized":False,
               "router_mode":"auto"}
    return {"signals":signals,"matched_pattern_cues":matched,
            "confidence":"low-rule-heuristic", "needs_review":True,
            "warning":"Untrusted language heuristic: verify actual objective, risk, scope, needed tools, and host permissions before action"}


def route_text(text: str) -> dict:
    data=intake(text)
    return {"ok":True,"intake":data,"route":choose(data["signals"]).as_dict()}
