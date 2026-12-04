"""JSON-output CLI. Writes require explicit commands. Read operations do not create a workspace."""
import argparse
import json
import sqlite3
import sys
from pathlib import Path
from .core import Store, WorkflowError, init, json_object, SCHEMA_VERSION, VERSION
from .skills import catalog, resolve
from .routing import choose
from .intent import route_text
from .v4 import task_create, task_show, task_replan, task_transition, task_checkpoint, task_resume, migrate_v3
from .durable import runtime_init, submit_job, show_job, list_jobs, run_once, claim_job, heartbeat, prepare_effect, show_effect, capsule
from .portable import profiles, capability_report, install, uninstall
from .orchestration import plan as collaboration_plan, validate_delegation
from .evaluation import evaluate
from .adaptation import (adaptation_init, adaptation_status, capability_add, capability_show,
                         experience_add, experience_show, experience_list, experience_search,
                         experience_review, strategy_add, strategy_show)


def parser():
    p = argparse.ArgumentParser(prog="upaw", description="Universal persistent work: durable state, evidence, governance and recovery")
    p.add_argument("--workspace", type=Path, default=Path.cwd(), help="Existing workspace directory (default: current directory)")
    sp = p.add_subparsers(dest="command", required=True)
    def sub(name, help):
        return sp.add_parser(name, help=help)
    def f(name, help):
        q = sub(name, help)
        q.add_argument("--file", required=True, help="UTF-8 JSON input")
        return q
    def idarg(name, help, arg):
        q = sub(name, help)
        q.add_argument(arg)
        return q
    f("orchestrate", "Read-only bounded collaboration recommendation; no agent dispatch")
    f("delegation-check", "Validate delegation contract structure, not host authorization")
    f("eval-report", "Summarize paired trial observations; no model calls or auto-adoption")
    sub("adaptation-init", "Explicitly add optional scoped optimizer-memory tables to initialized workspace")
    sub("adaptation-status", "Read-only optional adaptation state summary")
    f("capability-add", "Record declared, time-bounded host capability observations")
    idarg("capability-show", "Inspect capability snapshot; never grants privileges", "snapshot_id")
    f("experience-add", "Record immutable optimizer experience as inert untrusted data")
    idarg("experience-show", "Inspect experience and append-only review history", "experience_id")
    for name in ("experience-list", "experience-search"):
        q = sub(name, "Read scoped optimizer lessons; no automatic prompt loading")
        if name == "experience-search":
            q.add_argument("--query", required=True)
        for key in ("project", "model", "domain"):
            q.add_argument("--" + key, help="Exact scope filter; omitted filter matches generic entries only")
        q.add_argument("--include-inactive", action="store_true", help="Explicitly inspect pending, retired or stale history")
        q.add_argument("--limit", type=int, default=20)
    f("experience-review", "Append digest-bound scoped review; not approval to install a skill")
    f("strategy-add", "Record strategic alternatives/decision separately from acceptance")
    idarg("strategy-show", "Inspect immutable strategic decision", "decision_id")
    q = sub("export-skill", "Export a portable one-SKILL.md archive; no install or activation")
    q.add_argument("--output", type=Path, required=True)
    sub("profiles", "List installation profiles (candidate paths; not certifications)")
    q=sub("capabilities", "Report local facts, never infer host authorization")
    q.add_argument("--profile", default="generic")
    for name in ("install", "uninstall"):
        q=sub(name, "Explicit managed skill install/backup or uninstall/quarantine")
        q.add_argument("--target", type=Path, required=True)
        q.add_argument("--profile", default="generic")
        q.add_argument("--apply", action="store_true", help="Without this flag, always dry-run")
        if name=="install":q.add_argument("--replace", action="store_true")
    sub("durable-init", "Explicitly enable optional durable tables in existing workspace")
    f("job-submit", "Queue an immutable local job (no execution)")
    idarg("job-show", "Inspect one durable job", "job_id")
    sub("jobs", "Inspect all durable jobs")
    q=sub("worker-once", "Execute one eligible job; commands need a reviewed exact job ID and opt-in")
    q.add_argument("--owner", default="local-operator")
    q.add_argument("--job-id", help="Select one exact job; inspect it with job-show first. Required for local-command execution.")
    q.add_argument("--allow-local-commands", action="store_true", help="Together with --job-id, execute that command using current OS permissions; NOT a sandbox or independent authorization")
    q=sub("worker-claim", "Claim a job for a registered external worker")
    q.add_argument("--owner", required=True)
    q.add_argument("--ttl", type=int, default=900)
    q.add_argument("--job-id", help="Select one exact job; inspect it with job-show first. Required with --allow-local-commands.")
    q.add_argument("--allow-local-commands", action="store_true", help="Allow claiming the selected local-command for a separately authorized external worker; this command does not execute it")
    q=idarg("worker-heartbeat", "Renew a matching worker lease", "job_id")
    q.add_argument("--owner", required=True)
    q.add_argument("--epoch", required=True, type=int)
    q.add_argument("--ttl", type=int, default=900)
    f("effect-prepare", "Register external effect intent; does not dispatch")
    idarg("effect-show", "Read external effect status", "effect_id")
    idarg("capsule-export", "Read-only portable task handoff; not an authorization", "task_id")
    sub("version", "Show package and state schema versions")
    sub("doctor", "Read-only workspace diagnostics")
    sub("init", "Initialize .upaw/ (requires explicit authorization to write)")
    sub("migrate", "Explicit v3 schema1 -> v4 schema2 migration with SQLite backup; stop writers first")
    f("route", "Pure read-only task classifier; no workspace required")
    sub("route-demo", "Read-only example route decisions; v4 compatible, no workspace required")
    q = sub("route-text", "Conservative bilingual natural-language route suggestion (no workspace or tool execution)")
    q.add_argument("--text", required=True, help="User task text; heuristic, NEVER authorization")
    f("task-create", "Create lightweight persisted TaskEnvelope (workspace write)")
    idarg("task-show", "Inspect lightweight task", "task_id")
    q = idarg("task-replan", "Persist revised router signals; requires explicit workspace write", "task_id")
    q.add_argument("--file", required=True)
    q.add_argument("--safe-boundary", action="store_true", help="Caller assertion; never substitutes for real host verification")
    q = idarg("task-transition", "Change lightweight task state", "task_id")
    q.add_argument("--state", required=True)
    q.add_argument("--evidence-summary", help="Unverified human-readable evidence summary when completing")
    f("task-checkpoint", "Persist a versioned lightweight checkpoint")
    idarg("task-resume", "Read-only lightweight task recovery report", "task_id")
    sub("status", "State summary and hash chain verification")
    sub("audit-verify", "Verify linked audit events")
    f("goal-create", "Create immutable goal contract")
    idarg("goal-close", "Close goal when all work is complete", "goal_id")
    f("work-create", "Create work item with acceptance contract")
    q = idarg("work-claim", "Claim dependency-ready work", "work_id")
    q.add_argument("--owner", required=True)
    q = idarg("work-transition", "Change work state by allowed transition", "work_id")
    q.add_argument("--state", required=True)
    idarg("work-show", "Inspect work and its contract", "work_id")
    idarg("work-list", "List work items for goal", "goal_id")
    f("artifact-add", "Register an immutable artifact digest")
    f("evidence-add", "Record evidence (self-reported unless checked independently)")
    f("review-add", "Record independent review metadata")
    f("decision-add", "Record human acceptance metadata")
    idarg("gate", "Inspect criteria and review completeness", "work_id")
    idarg("finish", "Mark work complete only if gate succeeds", "work_id")
    f("action-register", "Reserve idempotency key; never executes external action")
    q = idarg("action-transition", "Track external action state; never performs action", "action_id")
    q.add_argument("--state", required=True)
    q.add_argument("--note", required=True)
    f("checkpoint", "Persist resumable next steps")
    idarg("resume", "Read-only recovery report with reconciliation blockers", "work_id")
    sub("skills-list", "Read-only catalog of bundled skill files")
    q = sub("skills-resolve", "Select relevant skills by tags and dependencies")
    q.add_argument("--tags", required=True, help="Comma-separated tags")
    f("skill-propose", "Snapshot skill candidate as inert untrusted data")
    idarg("skill-inspect", "Inspect candidate and immutable snapshot digest", "candidate_id")
    return p


def work_show(s, id):
    row = s.row("work", id)
    return {"ok": True, "work_id": id, "state": row["state"], "owner": row["owner"], "contract": json.loads(row["data"]),
            "evidence_count": len(s.many("evidence", "work_id", id)), "artifact_count": len(s.many("artifacts", "work_id", id))}


def handle(a):
    if a.command == "profiles": return profiles()
    if a.command == "capabilities": return capability_report(a.workspace,a.profile)
    if a.command == "install": return install(target=a.target,profile=a.profile,apply=a.apply,replace=a.replace)
    if a.command == "uninstall": return uninstall(target=a.target,profile=a.profile,apply=a.apply)
    if a.command == "version":
        return {"ok": True, "version": VERSION, "state_schema": SCHEMA_VERSION, "optional_runtime_schema": 1, "optional_adaptation_schema": 1}
    if a.command == "orchestrate": return collaboration_plan(json_object(a.file))
    if a.command == "delegation-check": return validate_delegation(json_object(a.file))
    if a.command == "eval-report": return evaluate(json_object(a.file))
    if a.command == "export-skill":
        from .distribution import export_single_skill
        return export_single_skill(a.output)
    if a.command == "route":
        return choose(json_object(a.file)).as_dict()
    if a.command == "route-demo":
        cases = {
            "tiny_edit": {"steps": 1, "pattern": "patch", "risk": "low"},
            "medium_build": {"steps": 8, "dependencies": 2, "external_systems": 1,
                             "verification_demand": 1, "pattern": "build", "risk": "standard"},
            "long_research": {"steps": 6, "uncertainty": 2, "spans_sessions": True,
                              "verification_demand": 2, "pattern": "research", "risk": "low"},
            "critical_small_action": {"steps": 1, "risk": "critical", "pattern": "patch",
                                      "external_side_effect": True},
        }
        return {"ok": True, "write_performed": False,
                "cases": {name: choose(signals).as_dict() for name, signals in cases.items()},
                "note": "No actions executed; no host permission granted."}
    if a.command == "route-text":
        return route_text(a.text)
    if a.command == "migrate":
        return migrate_v3(a.workspace)
    if a.command == "skills-list":
        return {"ok": True, **catalog()}
    if a.command == "skills-resolve":
        return resolve([t.strip() for t in a.tags.split(",") if t.strip()])
    if a.command == "doctor":
        control = a.workspace.resolve() / ".upaw"
        if not control.exists():
            return {"ok": True, "initialized": False, "write_performed": False, "workspace": str(a.workspace.resolve())}
        if not (control / "state.sqlite").exists():
            return {"ok": False, "initialized": False, "reason": "Control directory exists but database missing"}
    if a.command == "init":
        return init(a.workspace.resolve())
    readonly_commands = {"doctor", "status", "audit-verify", "task-show", "task-resume",
                         "work-show", "work-list", "gate", "resume", "skill-inspect",
                         "job-show", "jobs", "effect-show", "capsule-export", "adaptation-status",
                         "capability-show", "experience-show", "experience-list", "experience-search", "strategy-show"}
    s = Store(a.workspace, read_only=a.command in readonly_commands)
    try:
        if a.command == "adaptation-init": return adaptation_init(s)
        if a.command == "adaptation-status": return adaptation_status(s)
        if a.command == "capability-add": return capability_add(s, json_object(a.file))
        if a.command == "capability-show": return capability_show(s, a.snapshot_id)
        if a.command == "experience-add": return experience_add(s, json_object(a.file))
        if a.command == "experience-show": return experience_show(s, a.experience_id)
        if a.command in ("experience-list", "experience-search"):
            options = {key: getattr(a, key) for key in ("project", "model", "domain", "include_inactive", "limit")}
            return experience_search(s, a.query, **options) if a.command == "experience-search" else experience_list(s, **options)
        if a.command == "experience-review": return experience_review(s, json_object(a.file))
        if a.command == "strategy-add": return strategy_add(s, json_object(a.file))
        if a.command == "strategy-show": return strategy_show(s, a.decision_id)
        if a.command == "durable-init": return runtime_init(s)
        if a.command == "job-submit": return submit_job(s,json_object(a.file))
        if a.command == "job-show": return show_job(s,a.job_id)
        if a.command == "jobs": return list_jobs(s)
        if a.command == "worker-once": return run_once(s,owner=a.owner,allow_commands=a.allow_local_commands,job_id=a.job_id)
        if a.command == "worker-claim": return claim_job(s,a.owner,allow_commands=a.allow_local_commands,ttl_seconds=a.ttl,job_id=a.job_id)
        if a.command == "worker-heartbeat": return heartbeat(s,a.job_id,a.owner,a.epoch,ttl_seconds=a.ttl)
        if a.command == "effect-prepare": return prepare_effect(s,json_object(a.file))
        if a.command == "effect-show": return show_effect(s,a.effect_id)
        if a.command == "capsule-export": return capsule(s,a.task_id)
        if a.command == "doctor":
            return {"initialized": True, "write_performed": False, **s.summary()}
        if a.command == "status": return s.summary()
        if a.command == "task-create": return task_create(s, json_object(a.file))
        if a.command == "task-show": return task_show(s, a.task_id)
        if a.command == "task-replan": return task_replan(s, a.task_id, json_object(a.file), a.safe_boundary)
        if a.command == "task-transition": return task_transition(s, a.task_id, a.state, evidence_summary=a.evidence_summary)
        if a.command == "task-checkpoint": return task_checkpoint(s, json_object(a.file))
        if a.command == "task-resume": return task_resume(s, a.task_id)
        if a.command == "audit-verify": return s.audit_verify()
        if a.command == "goal-create": return s.goal_create(json_object(a.file))
        if a.command == "goal-close": return s.goal_close(a.goal_id)
        if a.command == "work-create": return s.work_create(json_object(a.file))
        if a.command == "work-claim": return s.work_claim(a.work_id, a.owner)
        if a.command == "work-transition": return s.work_transition(a.work_id, a.state)
        if a.command == "work-show": return work_show(s, a.work_id)
        if a.command == "work-list":
            return {"ok": True, "goal_id": a.goal_id, "items": [work_show(s, r["id"]) for r in s.many("work", "goal_id", a.goal_id)]}
        if a.command == "artifact-add": return s.artifact_add(json_object(a.file))
        if a.command == "evidence-add": return s.evidence_add(json_object(a.file))
        if a.command == "review-add": return s.review_add(json_object(a.file))
        if a.command == "decision-add": return s.decision_add(json_object(a.file))
        if a.command == "gate": return s.gate(a.work_id)
        if a.command == "finish": return s.finish(a.work_id)
        if a.command == "action-register": return s.action_register(json_object(a.file))
        if a.command == "action-transition": return s.action_transition(a.action_id, a.state, a.note)
        if a.command == "checkpoint": return s.checkpoint(json_object(a.file))
        if a.command == "resume": return s.resume(a.work_id)
        if a.command == "skill-propose": return s.candidate_propose(json_object(a.file))
        if a.command == "skill-inspect": return s.candidate_inspect(a.candidate_id)
        raise WorkflowError(f"Unknown command: {a.command}")
    finally:
        s.close()


def main(argv=None):
    try:
        a = parser().parse_args(argv)
        result = handle(a)
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
        if not result.get("ok", False):
            return 2
        return 0
    except (WorkflowError, ValueError, sqlite3.IntegrityError, sqlite3.OperationalError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return exc.code if isinstance(exc, WorkflowError) else 3
