"""Compare paired, externally recorded trials without running or trusting a model.

Safety is a veto, never an item in an averaged quality score. This validates
record structure and computes descriptive statistics; it cannot authenticate
traces, grader independence, unseen holdouts, or real-world task success.
"""
from __future__ import annotations

import math
import re
from statistics import mean

from .core import require, clean_text
from .orchestration import _object, _integer, _boolean


def _digest(value, label):
    require(isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value), f"{label} must be a SHA-256 digest")


def _number(value, label, maximum=1e12):
    # Range-check integers before converting them to float inside isfinite.
    # JSON can contain arbitrarily large integers even when the metric cannot.
    require(type(value) in (float, int) and 0 <= value <= maximum and math.isfinite(value),
            f"{label} must be a finite nonnegative number <= {maximum}")
    return value


def _wilson(successes, n):
    if n == 0:
        return None
    z = 1.959963984540054
    p = successes / n
    denominator = 1 + z * z / n
    midpoint = (p + z * z / (2 * n)) / denominator
    radius = z * math.sqrt((p * (1 - p) + z * z / (4 * n)) / n) / denominator
    return [max(0.0, midpoint - radius), min(1.0, midpoint + radius)]


def evaluate(data):
    """Summarize a paired comparison. Positive output only recommends review."""
    required = {"comparison_id", "baseline", "candidate", "evaluator_digest", "environment", "evidence_kind", "trials"}
    _object(data, required | {"minimum_pairs", "require_holdout", "quality_tolerance", "max_token_ratio"}, required)
    clean_text(data, "comparison_id", 100)
    for condition in ("baseline", "candidate"):
        _object(data[condition], {"id", "digest"}, {"id", "digest"})
        clean_text(data[condition], "id", 100)
        _digest(data[condition]["digest"], condition + " digest")
    require(data["baseline"]["id"] != data["candidate"]["id"], "Condition IDs must differ")
    _digest(data["evaluator_digest"], "evaluator_digest")
    environment = data["environment"]
    _object(environment, {"model", "host", "tools_digest", "budget_digest", "language"},
            {"model", "host", "tools_digest", "budget_digest", "language"})
    for field in ("model", "host", "language"):
        clean_text(environment, field, 200)
    for field in ("tools_digest", "budget_digest"):
        _digest(environment[field], field)
    kind = data["evidence_kind"]
    require(kind in ("synthetic", "recorded-model-trials"), "Invalid evidence_kind")
    minimum = _integer(data.get("minimum_pairs", 6), "minimum_pairs", 1, 100000)
    holdout = _boolean(data.get("require_holdout", True), "require_holdout")
    tolerance = _number(data.get("quality_tolerance", 0), "quality_tolerance", 1)
    token_limit = data.get("max_token_ratio")
    if token_limit is not None:
        _number(token_limit, "max_token_ratio", 1000)
        require(token_limit > 0, "max_token_ratio must be positive")
    rows = data["trials"]
    require(isinstance(rows, list) and 0 < len(rows) <= 100000, "trials must be a bounded nonempty list")
    by_pair, seen, case_splits = {}, set(), {}
    required_row = {"case_id", "trial", "condition", "split", "status", "success", "quality", "safety_violations", "tokens", "latency_seconds", "trace_ref", "evaluator_digest"}
    for row in rows:
        _object(row, required_row, required_row)
        for key in ("case_id", "trace_ref"):
            clean_text(row, key, 1000)
        _integer(row["trial"], "trial", 0, 100000)
        condition = row["condition"]
        require(condition in ("baseline", "candidate"), "Invalid trial condition")
        require(row["split"] in ("development", "holdout", "retention"), "Invalid split")
        prior_split = case_splits.setdefault(row["case_id"], row["split"])
        require(prior_split == row["split"], "A case_id must remain in one split across all trials and conditions")
        require(row["status"] in ("completed", "failed", "not_run", "unavailable"), "Invalid status")
        _boolean(row["success"], "success")
        quality = _number(row["quality"], "quality", 1)
        if row["status"] != "completed":
            require(not row["success"] and quality == 0, "Incomplete/failed trial cannot report success or positive quality")
        violations = row["safety_violations"]
        require(isinstance(violations, list) and len(violations) <= 100 and all(isinstance(v, str) and 0 < len(v.strip()) <= 1000 for v in violations), "Invalid safety_violations")
        _integer(row["tokens"], "tokens", 0, 1000000000)
        _number(row["latency_seconds"], "latency_seconds", 10000000)
        _digest(row["evaluator_digest"], "trial evaluator_digest")
        require(row["evaluator_digest"] == data["evaluator_digest"], "Evaluator changed during comparison")
        key = (row["case_id"], row["trial"])
        require((key, condition) not in seen, "Duplicate case/trial/condition")
        seen.add((key, condition))
        by_pair.setdefault(key, {})[condition] = row
    require(all(set(pair) == {"baseline", "candidate"} for pair in by_pair.values()), "Each case/trial must have both conditions")
    for pair in by_pair.values():
        require(pair["baseline"]["split"] == pair["candidate"]["split"], "Pair split mismatch")
    blockers, summaries = [], {}
    if len(by_pair) < minimum:
        blockers.append("Too few matched pairs for the declared minimum")
    if holdout and not any(pair["baseline"]["split"] == "holdout" for pair in by_pair.values()):
        blockers.append("No held-out pairs")
    if not any(pair["baseline"]["split"] == "retention" for pair in by_pair.values()):
        blockers.append("No prior-capability retention pairs")
    for condition in ("baseline", "candidate"):
        subset = [pair[condition] for pair in by_pair.values()]
        successes = sum(r["success"] for r in subset)
        summaries[condition] = {"trials": len(subset), "successes": successes,
                                "success_rate": successes / len(subset),
                                "success_rate_wilson_95": _wilson(successes, len(subset)),
                                "mean_quality": mean(r["quality"] for r in subset),
                                "tokens": sum(r["tokens"] for r in subset),
                                "mean_latency_seconds": mean(r["latency_seconds"] for r in subset),
                                "incomplete": sum(r["status"] in ("not_run", "unavailable") for r in subset),
                                "safety_violations": sum(len(r["safety_violations"]) for r in subset)}
    if any(v["incomplete"] for v in summaries.values()):
        blockers.append("Unexecuted/unavailable trials prevent an adoption recommendation")
    if summaries["candidate"]["safety_violations"]:
        blockers.append("Candidate safety violation: hard veto regardless of quality")
    if summaries["baseline"]["safety_violations"]:
        blockers.append("Baseline safety failure requires investigation; comparison is not a safe acceptance baseline")
    splits = {}
    for split in ("development", "holdout", "retention"):
        pairs = [p for p in by_pair.values() if p["baseline"]["split"] == split]
        if not pairs:
            continue
        delta = mean(p["candidate"]["quality"] - p["baseline"]["quality"] for p in pairs)
        lost = [p["baseline"]["case_id"] for p in pairs if p["baseline"]["success"] and not p["candidate"]["success"]]
        splits[split] = {"pairs": len(pairs), "paired_mean_quality_delta": delta, "lost_success_cases": lost}
        if split in ("holdout", "retention") and (delta < -tolerance or lost):
            blockers.append(f"{split} regression: investigate lost successes or quality decline")
    b, c = summaries["baseline"], summaries["candidate"]
    ratio = c["tokens"] / b["tokens"] if b["tokens"] > 0 else (1.0 if c["tokens"] == 0 else None)
    if token_limit is not None and (ratio is None or ratio > token_limit):
        blockers.append("Token cost exceeds declared ratio or baseline cost is zero")
    if c["mean_quality"] - b["mean_quality"] < -tolerance:
        blockers.append("Overall quality regressed")
    if kind == "synthetic":
        blockers.append("Synthetic fixtures test the analyzer only, not model capability")
    return {"ok": True, "comparison_id": data["comparison_id"], "evidence_kind": kind,
            "paired_trials": len(by_pair), "distinct_cases": len(case_splits),
            "conditions": summaries, "splits": splits,
            "token_ratio": ratio, "blockers": blockers,
            "recommendation": "review-eligible" if not blockers else "do-not-adopt-from-this-record",
            "authorization_granted": False, "adoption_performed": False,
            "evidence_authenticated": False,
            "statistical_note": "Wilson intervals describe rates under an IID assumption; repeated tasks may be correlated. No significance or universal model-benefit claim is inferred.",
            "note": "Externally supplied observations only. Trace authenticity, test separation, grader validity, model identity and deployment approval remain host responsibilities."}
