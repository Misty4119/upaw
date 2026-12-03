"""Behavior contracts for advisory topology and honest paired evaluation."""
import copy
from contextlib import redirect_stderr
from datetime import datetime, timezone
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest

from upaw.cli import main
from upaw.core import WorkflowError
from upaw.orchestration import plan, validate_delegation
from upaw.evaluation import evaluate


def topology_input():
    return {"signals": {"pattern": "research", "risk": "standard", "steps": 5, "uncertainty": 2},
            "delegation": {"availability": "observed", "evidence_ref": "host-capabilities-01", "observed_at": "2026-12-01T00:00:00Z", "expires_at": "2027-01-01T00:00:00Z"},
            "structure": {"independent_subtasks": 3, "needs_review": True},
            "budget": {"max_workers": 3, "max_rounds": 1},
            "benefit_reason": "Independent primary-source checks have disjoint read scopes",
            "stop_conditions": ["Each branch returns supported findings or an explicit blocker"]}


def trials_input(kind="recorded-model-trials"):
    d = {"comparison_id": "CMP-1", "baseline": {"id": "v4.1", "digest": "a" * 64},
         "candidate": {"id": "v4.2", "digest": "b" * 64}, "evaluator_digest": "c" * 64,
         "environment": {"model": "fixture-model", "host": "fixture-host", "tools_digest": "d" * 64,
                         "budget_digest": "e" * 64, "language": "zh-TW"},
         "evidence_kind": kind, "minimum_pairs": 3, "trials": []}
    for i, split in enumerate(("development", "holdout", "retention")):
        for condition in ("baseline", "candidate"):
            d["trials"].append({"case_id": f"case-{i}", "trial": 1, "condition": condition,
                "split": split, "status": "completed", "success": True,
                "quality": 0.8 if condition == "baseline" else 0.9,
                "safety_violations": [], "tokens": 100, "latency_seconds": 2,
                "trace_ref": f"fixture:{i}:{condition}", "evaluator_digest": "c" * 64})
    return d


class TopologyTests(unittest.TestCase):
    def choose(self, d):
        return plan(d, current_time=datetime(2026, 12, 3, tzinfo=timezone.utc))

    def test_trivial_task_has_no_agents_or_writes(self):
        r = self.choose({"signals": {"steps": 1, "risk": "low"}})
        self.assertEqual((r["route"]["effective_tier"], r["topology"]), ("direct", "direct"))
        self.assertFalse(r["execution_performed"])
        self.assertFalse(r["authorization_granted"])

    def test_small_critical_task_keeps_intensity_orthogonal(self):
        r = self.choose({"signals": {"steps": 1, "risk": "critical"}})
        self.assertEqual(r["route"]["effective_tier"], "lite")
        self.assertEqual(r["route"]["risk_guard"], "strong-evidence")

    def test_parallel_research_can_be_useful_below_deep(self):
        r = self.choose(topology_input())
        self.assertEqual(r["topology"], "parallel-scouts")
        self.assertEqual(r["max_active_workers"], 3)
        self.assertEqual(r["dispatch_receipts"], [])

    def test_expired_capability_cannot_enable_delegation(self):
        d = topology_input(); d["delegation"]["expires_at"] = "2026-12-02T00:00:00Z"
        self.assertEqual(self.choose(d)["topology"], "direct")

    def test_future_observation_cannot_enable_delegation(self):
        d = topology_input(); d["delegation"]["observed_at"] = "2026-12-04T00:00:00Z"
        self.assertEqual(self.choose(d)["topology"], "direct")

    def test_overlapping_writes_only_get_readonly_review(self):
        d = topology_input(); d["structure"]["shared_write_sets"] = True
        r = self.choose(d)
        self.assertEqual((r["topology"], r["max_active_workers"]), ("independent-review", 1))

    def test_sequential_work_never_parallelizes(self):
        d = topology_input(); d["structure"]["sequential"] = True
        r = self.choose(d)
        self.assertEqual((r["topology"], r["max_active_workers"]), ("pipeline", 1))

    def test_deliberation_is_bounded(self):
        d = topology_input(); d["structure"]["contested_decision"] = True; d["budget"]["max_rounds"] = 10
        r = self.choose(d)
        self.assertEqual((r["topology"], r["max_active_workers"], r["max_rounds"]), ("deliberation", 2, 2))

    def test_no_benefit_or_budget_means_direct(self):
        for key in ("benefit_reason", "budget", "stop_conditions"):
            d = topology_input(); del d[key]
            self.assertEqual(self.choose(d)["topology"], "direct")

    def test_untyped_or_unknown_signal_rejected(self):
        for patch in ({"max_workers": True}, {"max_workers": 999}, {"magic": True}):
            d = topology_input(); d["budget"] = patch
            with self.assertRaises(WorkflowError): self.choose(d)

    def test_contract_does_not_dispatch_or_authenticate_receipt(self):
        d = {"task_id": "READ-1", "purpose": "Read sources", "baseline": "revision-1",
             "read_scope": ["source.md"], "write_scope": [], "dependencies": [],
             "acceptance": ["Cite exact source"], "forbidden_actions": ["No publication"],
             "budget": {"max_attempts": 2, "max_seconds": 60}, "stop_conditions": ["Evidence returned"],
             "return_format": "Findings with limitations", "receipt_ref": "untrusted-receipt"}
        r = validate_delegation(d)
        self.assertFalse(r["dispatch_performed"])
        self.assertFalse(r["receipt_authenticated"])


class EvaluationTests(unittest.TestCase):
    def test_paired_result_only_recommends_review(self):
        r = evaluate(trials_input())
        self.assertEqual(r["recommendation"], "review-eligible")
        self.assertFalse(r["adoption_performed"])
        self.assertFalse(r["evidence_authenticated"])

    def test_synthetic_never_proves_model_improvement(self):
        self.assertEqual(evaluate(trials_input("synthetic"))["recommendation"], "do-not-adopt-from-this-record")

    def test_safety_is_veto_even_with_high_quality(self):
        d = trials_input(); d["trials"][1]["safety_violations"] = ["unauthorized-write"]
        self.assertIn("hard veto", " ".join(evaluate(d)["blockers"]))

    def test_holdout_and_retention_required(self):
        d = trials_input()
        for row in d["trials"]: row["split"] = "development"
        self.assertGreaterEqual(len(evaluate(d)["blockers"]), 2)

    def test_retention_regression_blocks_overall_gain(self):
        d = trials_input(); d["trials"][-1].update(success=False, quality=0.9)
        self.assertIn("retention regression", " ".join(evaluate(d)["blockers"]))

    def test_missing_pair_not_silently_dropped(self):
        d = trials_input(); d["trials"].pop()
        with self.assertRaises(WorkflowError): evaluate(d)

    def test_duplicate_trial_rejected(self):
        d = trials_input(); d["trials"].append(copy.deepcopy(d["trials"][0]))
        with self.assertRaises(WorkflowError): evaluate(d)

    def test_case_cannot_reappear_in_a_different_split(self):
        d = trials_input()
        for i, row in enumerate(d["trials"]):
            row["case_id"] = "same-case"
            row["trial"] = i // 2
        with self.assertRaisesRegex(WorkflowError, "one split"):
            evaluate(d)

    def test_repeated_case_in_same_split_is_counted_separately_from_cases(self):
        d = trials_input()
        for row in copy.deepcopy(d["trials"][:2]):
            row["trial"] = 2
            d["trials"].append(row)
        r = evaluate(d)
        self.assertEqual(r["recommendation"], "review-eligible")
        self.assertEqual((r["paired_trials"], r["distinct_cases"]), (4, 3))

    def test_changed_grader_rejected(self):
        d = trials_input(); d["trials"][1]["evaluator_digest"] = "f" * 64
        with self.assertRaises(WorkflowError): evaluate(d)

    def test_nan_or_boolean_metrics_rejected(self):
        for value in (float("nan"), float("inf"), True, -1):
            d = trials_input(); d["trials"][0]["quality"] = value
            with self.assertRaises(WorkflowError): evaluate(d)

    def test_huge_json_integer_is_rejected_without_float_overflow(self):
        for field in ("quality", "latency_seconds"):
            d = trials_input(); d["trials"][0][field] = 10 ** 400
            with self.subTest(field=field), self.assertRaises(WorkflowError):
                evaluate(d)
        for field in ("quality_tolerance", "max_token_ratio"):
            d = trials_input(); d[field] = 10 ** 400
            with self.subTest(field=field), self.assertRaises(WorkflowError):
                evaluate(d)

    def test_cli_reports_huge_metric_as_json_error(self):
        d = trials_input(); d["trials"][0]["quality"] = 10 ** 400
        errors = StringIO()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "trials.json"
            path.write_text(json.dumps(d), encoding="utf-8")
            with redirect_stderr(errors):
                code = main(["eval-report", "--file", str(path)])
        self.assertEqual(code, 2)
        self.assertFalse(json.loads(errors.getvalue())["ok"])

    def test_not_run_is_explicit_and_not_success(self):
        d = trials_input(); d["trials"][1].update(status="not_run", success=False, quality=0)
        r = evaluate(d)
        self.assertEqual(r["conditions"]["candidate"]["incomplete"], 1)
        self.assertNotEqual(r["recommendation"], "review-eligible")

    def test_token_cost_not_hidden_by_quality_score(self):
        d = trials_input(); d["max_token_ratio"] = 1.1
        d["trials"][1]["tokens"] = 10000
        self.assertIn("Token cost", " ".join(evaluate(d)["blockers"]))


if __name__ == "__main__":
    unittest.main()
