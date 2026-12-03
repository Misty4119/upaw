"""UPAW v4 additive single-host task operations and explicit v3->v4 migration.

No scheduling, external actions or authentication. CLI writes require host permission.
"""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from .core import Store, canonical, decode, now, require, slug_id, clean_text, SCHEMA_VERSION, VERSION, WorkflowError
from .routing import choose, RISKS

_EXTENSION = """
CREATE TABLE tasks(id TEXT PRIMARY KEY, data TEXT NOT NULL, state TEXT NOT NULL, tier TEXT NOT NULL);
CREATE TABLE routes(seq INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL, data TEXT NOT NULL,
  FOREIGN KEY(task_id) REFERENCES tasks(id));
CREATE TABLE task_checkpoints(id TEXT PRIMARY KEY, task_id TEXT NOT NULL, data TEXT NOT NULL,
  FOREIGN KEY(task_id) REFERENCES tasks(id));
"""


def _load_task_payload(data):
    require(isinstance(data, dict), "Task must be JSON object")
    tid = slug_id(data, "task_id")
    clean_text(data, "title", 300)
    clean_text(data, "objective")
    require(isinstance(data.get("done_when"), list) and data["done_when"] and
            all(isinstance(x, str) and x.strip() for x in data["done_when"]),
            "done_when must be a nonempty text list")
    signals = data.get("signals")
    require(isinstance(signals, dict), "signals must be a JSON object")
    plan = choose(signals)
    return tid, plan


def task_create(s: Store, data):
    tid, plan = _load_task_payload(data)
    with s.tx():
        require(s.conn.execute("SELECT 1 FROM work WHERE id=?", (tid,)).fetchone() is None,
                "Task ID collides with an existing Work; use distinct IDs")
        s.conn.execute("INSERT INTO tasks(id,data,state,tier) VALUES(?,?,?,?)",
                       (tid, canonical(data), "planned", plan.effective_tier))
        s.conn.execute("INSERT INTO routes(task_id,data) VALUES(?,?)", (tid, canonical(plan.as_dict())))
        s.event("task.created", tid, {"title": data["title"], "tier": plan.effective_tier,
                                     "plan": plan.as_dict()})
    return {"ok": True, "task_id": tid, "state": "planned", "route": plan.as_dict()}


def task_show(s: Store, tid):
    r = s.row("tasks", tid)
    last = s.conn.execute("SELECT data FROM routes WHERE task_id=? ORDER BY seq DESC LIMIT 1", (tid,)).fetchone()
    return {"ok": True, "task_id": tid, "state": r["state"], "tier": r["tier"],
            "contract": decode(r), "route": json.loads(last["data"]) if last else None,
            "checkpoint_count": s.conn.execute("SELECT COUNT(*) FROM task_checkpoints WHERE task_id=?", (tid,)).fetchone()[0]}


def task_replan(s: Store, tid, signals, safe_boundary=False):
    r = s.row("tasks", tid)
    require(r["state"] not in ("completed", "cancelled"), "Cannot replan terminal task")
    checkpoints = s.conn.execute("SELECT COUNT(*) FROM task_checkpoints WHERE task_id=?", (tid,)).fetchone()[0]
    plan = choose(signals, previous=r["tier"], safe_boundary=safe_boundary,
                  stable_checkpoints=checkpoints)
    data = decode(r)
    previous_signals = data["signals"]
    old_risk = previous_signals.get("risk", "unknown")
    new_risk = signals.get("risk", "unknown")
    if old_risk in ("standard", "high", "critical"):
        require(new_risk in ("standard", "high", "critical") and
                RISKS.index(new_risk) >= RISKS.index(old_risk),
                "Cannot lower recorded risk via replan; requires independently approved risk revision")
    if previous_signals.get("external_side_effect", False):
        require(signals.get("external_side_effect", False),
                "Cannot erase recorded external side-effect requirement via replan")
    data["signals"] = signals
    with s.tx():
        live = s.row("tasks", tid)
        require(live["state"] not in ("completed", "cancelled") and live["tier"] == r["tier"]
                and decode(live) == decode(r), "Task changed while replanning; reload and retry")
        s.conn.execute("UPDATE tasks SET data=?,tier=? WHERE id=?", (canonical(data), plan.effective_tier, tid))
        s.conn.execute("INSERT INTO routes(task_id,data) VALUES(?,?)", (tid, canonical(plan.as_dict())))
        s.event("task.rerouted", tid, {"old_tier": r["tier"], "plan": plan.as_dict()})
    return {"ok": True, "task_id": tid, "route": plan.as_dict()}


_TASK_NEXT = {"planned": {"running", "cancelled"}, "running": {"waiting", "review", "blocked", "cancelled"},
              "waiting": {"running", "blocked", "cancelled"}, "review": {"running", "completed", "cancelled"},
              "blocked": {"running", "cancelled"}, "completed": set(), "cancelled": set()}


def task_transition(s: Store, tid, target, *, evidence_summary=None):
    require(target in _TASK_NEXT, "Invalid task state")
    with s.tx():
        r = s.row("tasks", tid)
        require(target in _TASK_NEXT[r["state"]], f"Forbidden task transition {r['state']} -> {target}")
        if target == "completed":
            # Optional Runtime cannot be silently bypassed by lightweight
            # self-reported completion. Effects require the stronger Work gate.
            runtime = s.conn.execute("SELECT val FROM meta WHERE key='runtime_schema'").fetchone()
            if runtime is not None:
                bad_jobs = s.conn.execute("SELECT id,state FROM runtime_jobs WHERE task_id=? AND state!='checked'",(tid,)).fetchall()
                require(not bad_jobs, f"Unverified runtime jobs prevent lightweight task completion: {[(x['id'],x['state']) for x in bad_jobs]}")
                effects = s.conn.execute("SELECT id,status FROM runtime_effects WHERE task_ref=?",(tid,)).fetchall()
                require(not effects, 'External effects require verified Work Gate; lightweight task completion forbidden')
            require(evidence_summary and isinstance(evidence_summary, str) and evidence_summary.strip(),
                    "Completing a lightweight task requires an explicit evidence summary; summary is NOT independently verified")
            plan = task_show(s, tid)["route"]
            require(not plan["authorization_required"], "Task with external effects cannot use lightweight completion; use verified host adapter / Work Gate")
            require(plan["risk_guard"] in ("standard-evidence", "read-only-until-classified"),
                    "Risky task requires host-backed acceptance / enhanced Work Gate")
        s.conn.execute("UPDATE tasks SET state=? WHERE id=?", (target, tid))
        s.event("task.transition", tid, {"from": r["state"], "to": target,
                                         "evidence_summary": evidence_summary,
                                         "evidence_strength": "self-reported" if evidence_summary else None})
    return {"ok": True, "task_id": tid, "state": target,
            "warning": "Lightweight completion is self-reported, not independently attested" if target == "completed" else None}


def task_checkpoint(s: Store, data):
    cid = slug_id(data, "checkpoint_id")
    tid = slug_id(data, "task_id")
    t = s.row("tasks", tid)
    require(t["state"] not in ("completed", "cancelled"), "Cannot checkpoint terminal task")
    clean_text(data, "summary")
    require(isinstance(data.get("next_steps"), list) and bool(data["next_steps"]) and
            all(isinstance(x, str) and x.strip() for x in data["next_steps"]), "next_steps must be nonempty text list")
    require(isinstance(data.get("uncertain_actions", []), list), "uncertain_actions must be list")
    data = {**data, "created_at": now(), "checkpoint_schema_version": 2,
            "task_contract": canonical(decode(t))}
    with s.tx():
        require(s.row("tasks", tid)["state"] not in ("completed", "cancelled"), "Cannot checkpoint terminal task")
        s.conn.execute("INSERT INTO task_checkpoints(id,task_id,data) VALUES(?,?,?)", (cid, tid, canonical(data)))
        s.event("task.checkpoint", cid, {"task_id": tid, "uncertain_actions": data.get("uncertain_actions", [])})
    return {"ok": True, "checkpoint_id": cid, "task_id": tid}


def task_resume(s: Store, tid):
    t = task_show(s, tid)
    row = s.conn.execute("SELECT data FROM task_checkpoints WHERE task_id=? ORDER BY rowid DESC LIMIT 1", (tid,)).fetchone()
    cp = json.loads(row["data"]) if row else None
    blockers = []
    if cp is None: blockers.append("No checkpoint; reconstruct from verified sources")
    if cp is not None and cp.get("uncertain_actions"):
        blockers.append("Reconcile uncertain external operations with actual providers before retry")
    if t["state"] in ("completed", "cancelled"):
        blockers.append("Task is terminal")
    if cp is not None and cp.get("task_contract") != canonical(t["contract"]):
        blockers.append("Task contract changed since checkpoint; revalidate plan and evidence")
    effects = s.runtime_effects(tid)
    pending_effects = [{"effect_id": e["id"], "status": e["status"]}
                       for e in effects if e["status"] != "verified"]
    if pending_effects:
        blockers.append("Runtime effects require provider reconciliation; do not replay unknown outcomes")
    if effects:
        try:
            s.effect_parent(tid)
        except WorkflowError as exc:
            blockers.append(str(exc))
    pending_jobs = []
    if s.conn.execute("SELECT val FROM meta WHERE key='runtime_schema'").fetchone() is not None:
        pending_jobs = [dict(r) for r in s.conn.execute("SELECT id,state FROM runtime_jobs WHERE task_id=? AND state NOT IN ('checked','cancelled') ORDER BY created_at,id", (tid,))]
        if pending_jobs:
            blockers.append("Runtime jobs remain pending or unverified; inspect live job state")
    audit = s.audit_verify()
    if not audit["ok"]:
        blockers.append("Audit event hash chain invalid")
    return {"ok": not blockers, "task": t, "checkpoint": cp, "blockers": blockers,
            "effects_needing_reconciliation": pending_effects, "pending_jobs": pending_jobs, "audit": audit,
            "warning": "Resume is read-only guidance; it does not execute tool operations"}


def migrate_v3(workspace: Path):
    """Explicit one-way schema upgrade with SQLite online backup. Stop other writers first.

    sqlite3.backup includes WAL state. A backup is retained and must not be treated
    as a synchronized copy if other processes keep writing during migration.
    """
    root = workspace.resolve()
    db = root / '.upaw' / 'state.sqlite'
    require(not (root / '.upaw').is_symlink(), "Control directory symlink not allowed")
    require(db.is_file() and not db.is_symlink() and db.resolve().is_relative_to(root),
            "Existing in-workspace non-symlink .upaw/state.sqlite required")
    source = sqlite3.connect(f'{db.as_uri()}?mode=rw', uri=True, timeout=15)
    backup = None
    try:
        source.execute('PRAGMA foreign_keys=ON')
        v = source.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()
        require(v is not None and int(v[0]) == 1, "Only schema v1 -> v2 migration supported; existing v2 requires no migration")
        require(source.execute('PRAGMA integrity_check').fetchone()[0] == 'ok', 'Source SQLite integrity check failed')
        folder = root / '.upaw' / 'backups'
        require(not folder.is_symlink(), "Migration backup directory symlink not allowed")
        folder.mkdir(mode=0o700, exist_ok=True)
        require(folder.resolve().is_relative_to(root) and not folder.is_symlink(),
                "Migration backup directory must stay within workspace")
        stamp = now().replace(':','-').replace('+','-')
        backup = folder / f'schema1-{stamp}.sqlite'
        require(not backup.exists(), "Refusing to overwrite migration backup")
        dest = sqlite3.connect(backup)
        try:
            source.backup(dest)
            require(dest.execute('PRAGMA integrity_check').fetchone()[0] == 'ok', 'Backup integrity check failed')
        finally:
            dest.close()
        backup.chmod(0o600)
        source.execute('BEGIN IMMEDIATE')
        try:
            for sql in _EXTENSION.split(';'):
                if sql.strip(): source.execute(sql)
            source.execute("UPDATE meta SET val=? WHERE key='schema_version'", (str(SCHEMA_VERSION),))
            source.execute("UPDATE meta SET val=? WHERE key='package_version'", (VERSION,))
            source.commit()
        except Exception:
            source.rollback()
            raise
        return {"ok": True, "old_schema": 1, "new_schema": 2, "backup": str(backup),
                "warning": "Migration requires exclusive operational access; keep backup until verification"}
    finally:
        source.close()
