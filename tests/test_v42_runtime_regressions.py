"""Regression checks for verified v4.1 lifecycle, effect and path-handling defects.

All provider integrations are in-process fakes. Commands only touch disposable
temporary workspaces; no credentials, network or production resources are used.
"""
import json
import os
import sys
import tempfile
import unittest
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from upaw.adapters import AuthorityDecision, EffectReceipt, HostUnavailable
from upaw.core import Store, WorkflowError, canonical, decode, init, json_object, object_digest
from upaw.durable import (claim_job, dispatch_effect, finish_claim, prepare_effect,
                          reconcile_effect, run_once, runtime_init, show_effect,
                          show_job, submit_job)
from upaw.v4 import (migrate_v3, task_checkpoint, task_create, task_resume,
                     task_transition)


class FakeHost:
    def __init__(self, lost=False, on_policy=None, verdict=True, allowed=True):
        self.lost = lost
        self.on_policy = on_policy
        self.verdict = verdict
        self.allowed = allowed
        self.executions = 0

    def evaluate(self, operation):
        if self.on_policy:
            self.on_policy()
        return AuthorityDecision(self.allowed, "test-policy", operation.principal_ref,
                                 object_digest(asdict(operation)),
                                 (datetime.now(timezone.utc) + timedelta(minutes=1)).isoformat(),
                                 "Disposable fixture policy")

    def dispatch(self, operation, key, authority):
        self.executions += 1
        if self.lost:
            raise RuntimeError("Simulated lost acknowledgment; no external call")
        return EffectReceipt("fake-provider", "fake-operation", operation.arguments_digest,
                             "applied", datetime.now(timezone.utc).isoformat(),
                             "fixture-proof", "fixture-verifier")

    def verify(self, operation, receipt):
        return self.verdict


class RuntimeRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        init(self.root)
        self.s = Store(self.root)
        self.addCleanup(self.s.close)
        runtime_init(self.s)
        self.s.goal_create({"goal_id":"G", "title":"Bounded test", "objective":"Verify local results",
                            "success_criteria":["Result checked"]})

    def task(self, tid="T"):
        task_create(self.s, {"task_id":tid, "title":"Local test", "objective":"Check result",
                            "done_when":["Result checked"], "signals":{"risk":"low"}})

    def work(self, wid="W", risk="low", human=False):
        criterion = {"id":"C", "description":"Local result", "mode":"human" if human else "objective"}
        if not human:
            criterion["validation"] = {"kind":"text_contains", "needle":"expected result"}
        self.s.work_create({"work_id":wid, "goal_id":"G", "title":"Local work", "risk":risk,
                            "criteria":[criterion]})
        self.s.work_claim(wid, "owner")
        if not human:
            name = wid + ".txt"
            (self.root / name).write_text("expected result", encoding="utf-8")
            self.s.artifact_add({"artifact_id":"A-"+wid, "work_id":wid, "kind":"local",
                                 "path":name, "media_type":"text/plain"})
            self.s.evidence_add({"evidence_id":"E-"+wid, "work_id":wid, "criterion_id":"C",
                                 "artifact_id":"A-"+wid, "origin":"local-file", "outcome":"PASS",
                                 "method":"inspect", "summary":"Observed fixture"})
        self.s.work_transition(wid, "review")

    def effect(self, ref="W", eid="FX", risk="critical"):
        return prepare_effect(self.s, {"effect_id":eid, "task_ref":ref, "idempotency_key":eid,
                                       "principal_ref":"test-principal", "action":"fixture",
                                       "resource":"fake-only", "arguments_digest":"a"*64, "risk":risk})

    def dispatch(self, eid="FX", host=None):
        host = host or FakeHost()
        return dispatch_effect(self.s, eid, policy=host, executor=host, verifier=host)

    def review(self, rid, wid="W"):
        self.s.review_add({"review_id":rid, "work_id":wid, "reviewer":rid,
                           "verdict":"approve", "lens":"fixture", "summary":"Reviewed current fixture"})

    def command(self, jid="J", tid="T"):
        return submit_job(self.s, {"job_id":jid, "task_id":tid, "kind":"local-command",
                                   "argv":[sys.executable, "-c",
                                           "from pathlib import Path; Path('sentinel.txt').write_text('ran')"]})

    def test_uncertain_effect_blocks_work_completion_and_raises_risk(self):
        self.work()
        self.effect()
        self.dispatch(host=FakeHost(lost=True))
        gate = self.s.gate("W")
        self.assertFalse(gate["ok"])
        self.assertEqual(gate["effective_risk"], "critical")
        self.assertTrue(any("uncertain" in item for item in gate["blockers"]))
        with self.assertRaises(WorkflowError):
            self.s.finish("W")

    def test_verified_critical_effect_requires_reviewers_for_effect_risk(self):
        self.work()
        self.effect()
        self.dispatch()
        self.assertFalse(self.s.gate("W")["ok"])
        self.review("reviewer-one")
        self.assertFalse(self.s.gate("W")["ok"])
        self.review("reviewer-two")
        self.assertTrue(self.s.gate("W")["ok"])
        self.assertEqual(self.s.finish("W")["state"], "completed")

    def test_verified_unknown_risk_effect_still_blocks_classification(self):
        self.work()
        self.effect(risk="unknown")
        self.dispatch()
        self.review("reviewer-one")
        self.review("reviewer-two")
        gate = self.s.gate("W")
        self.assertFalse(gate["ok"])
        self.assertEqual(gate["effective_risk"], "unknown")

    def test_effect_changes_invalidate_human_acceptance_and_review(self):
        self.work(human=True, risk="standard")
        self.s.decision_add({"decision_id":"D1", "work_id":"W", "criterion_id":"C",
                             "actor":"acceptor", "verdict":"accept", "reason":"Before effect"})
        self.review("reviewer-one")
        self.assertTrue(self.s.gate("W")["ok"])
        acceptance_before = self.s.acceptance_snapshot("W")
        review_before = self.s.review_snapshot("W")
        self.effect(risk="standard")
        self.dispatch()
        self.assertNotEqual(acceptance_before, self.s.acceptance_snapshot("W"))
        self.assertNotEqual(review_before, self.s.review_snapshot("W"))
        self.assertFalse(self.s.gate("W")["ok"])
        self.s.decision_add({"decision_id":"D2", "work_id":"W", "criterion_id":"C",
                             "actor":"acceptor", "verdict":"accept", "reason":"After verified effect"})
        self.review("reviewer-two")
        self.assertTrue(self.s.gate("W")["ok"])

    def test_resume_reports_effect_not_just_legacy_action_ledger(self):
        self.work()
        self.s.checkpoint({"checkpoint_id":"CP", "work_id":"W", "summary":"Local result ready",
                           "next_steps":["Review provider outcome"]})
        self.effect()
        self.dispatch(host=FakeHost(lost=True))
        result = self.s.resume("W")
        self.assertFalse(result["ok"])
        self.assertEqual(result["effects_needing_reconciliation"], [{"effect_id":"FX", "status":"uncertain"}])

    def test_task_resume_checks_live_runtime_state(self):
        self.task()
        task_checkpoint(self.s, {"checkpoint_id":"CP", "task_id":"T", "summary":"Checkpoint",
                                 "next_steps":["Continue"]})
        self.effect(ref="T")
        self.dispatch(host=FakeHost(lost=True))
        self.assertFalse(task_resume(self.s, "T")["ok"])

    def test_prepare_effect_rejects_terminal_work_and_task(self):
        self.work()
        self.s.finish("W")
        with self.assertRaises(WorkflowError):
            self.effect()
        self.task()
        task_transition(self.s, "T", "cancelled")
        with self.assertRaises(WorkflowError):
            self.effect(ref="T")

    def test_dispatch_rejects_cancellation_during_policy_evaluation(self):
        self.task()
        self.effect(ref="T")
        host = FakeHost(on_policy=lambda: task_transition(self.s, "T", "cancelled"))
        with self.assertRaises(WorkflowError):
            self.dispatch(host=host)
        self.assertEqual(host.executions, 0)
        self.assertEqual(show_effect(self.s, "FX")["effect"]["status"], "prepared")

    def test_expiry_is_rechecked_after_waiting_for_transaction(self):
        self.task()
        self.effect(ref="T")
        host = FakeHost()
        clock = datetime.now(timezone.utc)
        class AdvancingClock:
            calls = 0
            fromisoformat = staticmethod(datetime.fromisoformat)
            @classmethod
            def now(cls, tz=None):
                cls.calls += 1
                return clock + timedelta(minutes=2 if cls.calls > 1 else 0)
        with patch("upaw.durable.datetime", AdvancingClock):
            with self.assertRaises(WorkflowError):
                self.dispatch(host=host)
        self.assertEqual(host.executions, 0)
        self.assertEqual(show_effect(self.s, "FX")["effect"]["status"], "prepared")

    def test_uncertain_effect_can_be_reconciled_after_task_cancellation(self):
        self.task()
        self.effect(ref="T")
        self.dispatch(host=FakeHost(lost=True))
        task_transition(self.s, "T", "cancelled")
        receipt = EffectReceipt("fake", "lookup", "a"*64, "applied",
                                datetime.now(timezone.utc).isoformat(), "fixture-proof", "fixture")
        self.assertTrue(reconcile_effect(self.s, "FX", receipt, verifier=FakeHost())["ok"])

    def test_cancelled_queued_command_is_never_executed(self):
        self.task()
        self.command()
        task_transition(self.s, "T", "cancelled")
        self.assertFalse(run_once(self.s, allow_commands=True, job_id="J")["claimed"])
        self.assertEqual(show_job(self.s, "J")["job"]["state"], "cancelled")
        self.assertFalse((self.root / "sentinel.txt").exists())

    def test_local_command_opt_in_requires_specific_job_selection(self):
        self.task()
        self.command()
        result = run_once(self.s, allow_commands=True)
        self.assertFalse(result.get("claimed", False))
        self.assertEqual(show_job(self.s, "J")["job"]["state"], "queued")
        self.assertFalse((self.root / "sentinel.txt").exists())

    def test_external_worker_must_select_exact_local_command_job(self):
        self.task()
        self.command()
        with self.assertRaises(WorkflowError):
            claim_job(self.s, "worker", allow_commands=True)
        self.assertEqual(show_job(self.s, "J")["job"]["state"], "queued")
        exact = claim_job(self.s, "worker", allow_commands=True, job_id="J")
        self.assertTrue(exact["claimed"])
        self.assertEqual(exact["job"]["id"], "J")

    def test_local_command_discards_stdout_and_stderr_without_buffering_them(self):
        self.task()
        submit_job(self.s, {"job_id":"J", "task_id":"T", "kind":"local-command",
                            "argv":[sys.executable, "-c",
                                    "import sys; sys.stdout.write('x'*1048576); sys.stderr.write('y'*1048576)"],
                            "timeout_seconds":5})
        result = run_once(self.s, allow_commands=True, job_id="J")
        self.assertTrue(result["ok"])
        self.assertEqual(result["state"], "awaiting_review")
        self.assertEqual(result["result"]["returncode"], 0)
        self.assertNotIn("stdout_sha256", result["result"])
        self.assertNotIn("stderr_sha256", result["result"])
        self.assertNotIn("stdout_bytes", result["result"])
        self.assertNotIn("stderr_bytes", result["result"])

    def test_cancellation_after_claim_before_execution_stops_command(self):
        self.task()
        self.command()
        original_claim = claim_job
        def claim_then_cancel(*args, **kwargs):
            result = original_claim(*args, **kwargs)
            task_transition(self.s, "T", "cancelled")
            return result
        with patch("upaw.durable.claim_job", side_effect=claim_then_cancel):
            result = run_once(self.s, allow_commands=True, job_id="J")
        self.assertEqual(result["state"], "cancelled")
        self.assertFalse((self.root / "sentinel.txt").exists())

    def test_command_cannot_use_checked_status_to_bypass_task_gate(self):
        self.task()
        self.command()
        claim = claim_job(self.s, "worker", allow_commands=True, job_id="J")["job"]
        with self.assertRaises(WorkflowError):
            finish_claim(self.s, "J", "worker", claim["epoch"], "checked", {"ok":True})

    def test_task_and_work_ids_cannot_collide(self):
        self.work(wid="shared")
        with self.assertRaises(WorkflowError):
            self.task(tid="shared")
        self.task(tid="other")
        with self.assertRaises(WorkflowError):
            self.work(wid="other")

    def test_legacy_ambiguous_reference_fails_closed(self):
        self.work()
        self.effect()
        # Emulate a previously valid v4.1 database that used overlapping IDs.
        with self.s.tx():
            self.s.conn.execute("INSERT INTO tasks(id,data,state,tier) VALUES(?,?,?,?)",
                                ("W", canonical({"task_id":"W"}), "planned", "direct"))
        with self.assertRaises(WorkflowError):
            self.effect(eid="FX2")
        with self.assertRaises(WorkflowError):
            self.dispatch()
        self.assertFalse(self.s.gate("W")["ok"])

    def test_truthy_policy_string_does_not_authorize_dispatch(self):
        self.task()
        self.effect(ref="T")
        host = FakeHost(allowed="false")
        with self.assertRaises(HostUnavailable):
            self.dispatch(host=host)
        self.assertEqual(host.executions, 0)

    def test_truthy_verifier_string_is_not_a_verified_receipt(self):
        self.task()
        self.effect(ref="T")
        result = self.dispatch(host=FakeHost(verdict="false"))
        self.assertEqual(result["status"], "uncertain")


class ParserAndSnapshotRegressionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_duplicate_nested_json_keys_are_rejected(self):
        path = self.root / "duplicate.json"
        path.write_text('{"signals":{"risk":"critical","risk":"low"}}', encoding="utf-8")
        with self.assertRaises(WorkflowError):
            json_object(path)

    def test_nonfinite_json_numbers_are_rejected(self):
        path = self.root / "number.json"
        for value in ("NaN", "Infinity", "-Infinity", "1e999"):
            with self.subTest(value=value):
                path.write_text('{"value":'+value+'}', encoding="utf-8")
                with self.assertRaises(WorkflowError):
                    json_object(path)

    def test_canonical_json_rejects_nonfinite_values(self):
        for value in (float("inf"), float("-inf"), float("nan")):
            with self.subTest(value=str(value)), self.assertRaises(ValueError):
                canonical({"value":value})

    def test_sqlite_paths_with_uri_delimiters_open_correct_database(self):
        if os.name != "posix":
            self.skipTest("Windows does not permit '?' in directory names")
        root = self.root / "a?b#c%25"
        root.mkdir()
        init(root)
        s = Store(root)
        self.addCleanup(s.close)
        self.assertEqual(s.summary()["counts"]["goals"], 0)
        ro = Store(root, read_only=True)
        self.addCleanup(ro.close)
        self.assertTrue(ro.audit_verify()["ok"])
        self.assertFalse((self.root / "a").exists())

    def test_migration_supports_uri_delimiters_and_keeps_backup(self):
        if os.name != "posix":
            self.skipTest("Windows does not permit '?' in directory names")
        root = self.root / "migration?test#one"
        root.mkdir()
        init(root)
        s = Store(root)
        with s.tx():
            for table in ("task_checkpoints", "routes", "tasks"):
                s.conn.execute("DROP TABLE " + table)
            s.conn.execute("UPDATE meta SET val='1' WHERE key='schema_version'")
        s.close()
        result = migrate_v3(root)
        self.assertTrue(result["ok"])
        self.assertTrue(Path(result["backup"]).is_file())
        s = Store(root)
        self.addCleanup(s.close)
        self.assertEqual(s.summary()["counts"]["tasks"], 0)

    def test_candidate_snapshot_directory_symlink_cannot_write_outside(self):
        outside = self.root / "outside"
        outside.mkdir()
        workspace = self.root / "workspace"
        workspace.mkdir()
        init(workspace)
        s = Store(workspace)
        self.addCleanup(s.close)
        (workspace / "candidate.md").write_text("candidate", encoding="utf-8")
        folder = workspace / ".upaw" / "candidates"
        folder.rmdir()
        folder.symlink_to(outside, target_is_directory=True)
        with self.assertRaises(WorkflowError):
            s.candidate_propose({"candidate_id":"C", "purpose":"fixture", "path":"candidate.md"})
        self.assertEqual(list(outside.iterdir()), [])

    def test_existing_corrupt_snapshot_is_not_silently_reused(self):
        init(self.root)
        s = Store(self.root)
        self.addCleanup(s.close)
        (self.root / "candidate.md").write_text("candidate", encoding="utf-8")
        first = s.candidate_propose({"candidate_id":"C1", "purpose":"fixture", "path":"candidate.md"})
        target = self.root / ".upaw" / "candidates" / first["sha256"]
        target.chmod(0o600)
        target.write_text("corrupt", encoding="utf-8")
        with self.assertRaises(WorkflowError):
            s.candidate_propose({"candidate_id":"C2", "purpose":"fixture", "path":"candidate.md"})

    def test_candidate_metadata_cannot_override_inspection_ok(self):
        init(self.root)
        s = Store(self.root)
        self.addCleanup(s.close)
        (self.root / "candidate.md").write_text("candidate", encoding="utf-8")
        result = s.candidate_propose({"candidate_id":"C", "purpose":"fixture", "path":"candidate.md", "ok":True})
        target = self.root / ".upaw" / "candidates" / result["sha256"]
        target.chmod(0o600)
        target.write_text("changed", encoding="utf-8")
        self.assertFalse(s.candidate_inspect("C")["ok"])


if __name__ == "__main__":
    unittest.main()
