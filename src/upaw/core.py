"""Local explicit-control core state engine. External effects require separate host integration."""
from __future__ import annotations
import hashlib
import json
import math
import os
import shutil
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

VERSION = "4.2.1"
SCHEMA_VERSION = 2
RISK_REVIEW = {"low": 0, "standard": 1, "high": 2, "critical": 2}
WORK_STATES = ("planned", "ready", "running", "waiting", "review", "completed", "blocked", "failed", "cancelled")
ALLOWED_TRANSITIONS = {
    "planned": {"ready", "cancelled"},
    "ready": {"running", "blocked", "cancelled"},
    "running": {"waiting", "review", "blocked", "failed", "cancelled"},
    "waiting": {"running", "blocked", "cancelled"},
    "review": {"running", "completed", "blocked", "cancelled"},
    "blocked": {"ready", "cancelled"},
    "failed": {"ready", "cancelled"},
    "completed": set(), "cancelled": set(),
}
ACTION_STATES = {"reserved", "in_flight", "confirmed", "failed", "uncertain", "compensated"}
ACTION_NEXT = {
    "reserved": {"in_flight", "failed"},
    "in_flight": {"confirmed", "failed", "uncertain"},
    "uncertain": {"confirmed", "failed", "compensated"},
    "confirmed": set(), "failed": set(), "compensated": set(),
}

class WorkflowError(Exception):
    def __init__(self, message: str, code: int = 2):
        super().__init__(message)
        self.code = code


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def object_digest(obj) -> str:
    return digest(canonical(obj).encode("utf-8"))


def require(condition, message):
    if not condition:
        raise WorkflowError(message)


def slug_id(obj, key):
    value = obj.get(key)
    require(isinstance(value, str) and 1 <= len(value) <= 100 and all(c.isascii() and (c.isalnum() or c in "-_.") for c in value), f"Invalid {key}: ASCII letters, digits, dash, underscore, dot only")
    return value


def clean_text(obj, field, maximum=20000):
    val = obj.get(field)
    require(isinstance(val, str) and 0 < len(val.strip()) <= maximum, f"{field} must be non-empty text")
    return val


def json_object(file):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def invalid_constant(value):
        raise WorkflowError(f"Non-finite JSON number is not allowed: {value}")

    def finite_float(value):
        result = float(value)
        require(math.isfinite(result), "JSON number exceeds finite floating-point range")
        return result

    try:
        data = json.loads(Path(file).read_text(encoding="utf-8"),
                          object_pairs_hook=unique_object, parse_constant=invalid_constant,
                          parse_float=finite_float)
        require(isinstance(data, dict), "Input must be a JSON object")
        return data
    except (OSError, UnicodeError, json.JSONDecodeError) as e:
        raise WorkflowError(f"Unable to read JSON: {e}") from e


def safe_local(root: Path, relative: str) -> Path:
    require(isinstance(relative, str) and bool(relative.strip()), "Local artifact path required")
    val = Path(relative)
    require(not val.is_absolute(), "Artifact paths must be relative to workspace")
    resolved = (root / val).resolve()
    require(resolved.is_relative_to(root.resolve()), "Artifact path escapes workspace")
    cursor = root
    for part in val.parts:
        cursor = cursor / part
        require(not cursor.is_symlink(), "Artifact path traverses a symlink component")
    require(resolved.is_file(), "Artifact must be an existing regular file")
    require(not (root / val).is_symlink(), "Symlink artifact paths are not accepted")
    require(not resolved.is_relative_to((root / ".upaw").resolve()), "Control files cannot be registered as artifacts")
    return resolved


def file_digest(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


def encode(obj):
    return canonical(obj)


def decode(row, key="data"):
    return json.loads(row[key])


def init(workspace: Path):
    require(workspace.exists() and workspace.is_dir(), "Workspace must be an existing directory")
    control = workspace / ".upaw"
    require(not control.exists(), "Already initialized; will not overwrite .upaw")
    control.mkdir(mode=0o700)
    try:
        (control / "candidates").mkdir(mode=0o700)
        conn = sqlite3.connect(control / "state.sqlite")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        conn.executescript("""
        CREATE TABLE meta(key TEXT PRIMARY KEY, val TEXT NOT NULL);
        CREATE TABLE goals(id TEXT PRIMARY KEY, data TEXT NOT NULL, state TEXT NOT NULL);
        CREATE TABLE work(id TEXT PRIMARY KEY, goal_id TEXT NOT NULL, data TEXT NOT NULL,
          state TEXT NOT NULL, owner TEXT, FOREIGN KEY(goal_id) REFERENCES goals(id));
        CREATE TABLE artifacts(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, data TEXT NOT NULL,
          FOREIGN KEY(work_id) REFERENCES work(id));
        CREATE TABLE evidence(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, criterion_id TEXT NOT NULL,
          data TEXT NOT NULL, FOREIGN KEY(work_id) REFERENCES work(id));
        CREATE TABLE reviews(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, reviewer TEXT NOT NULL,
          data TEXT NOT NULL, FOREIGN KEY(work_id) REFERENCES work(id));
        CREATE TABLE decisions(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, criterion_id TEXT NOT NULL,
          data TEXT NOT NULL, FOREIGN KEY(work_id) REFERENCES work(id));
        CREATE TABLE actions(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, idem_key TEXT UNIQUE NOT NULL,
          state TEXT NOT NULL, data TEXT NOT NULL, FOREIGN KEY(work_id) REFERENCES work(id));
        CREATE TABLE checkpoints(id TEXT PRIMARY KEY, work_id TEXT NOT NULL, data TEXT NOT NULL,
          FOREIGN KEY(work_id) REFERENCES work(id));
        CREATE TABLE candidates(id TEXT PRIMARY KEY, data TEXT NOT NULL);
        CREATE TABLE tasks(id TEXT PRIMARY KEY, data TEXT NOT NULL, state TEXT NOT NULL, tier TEXT NOT NULL);
        CREATE TABLE routes(seq INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT NOT NULL, data TEXT NOT NULL,
          FOREIGN KEY(task_id) REFERENCES tasks(id));
        CREATE TABLE task_checkpoints(id TEXT PRIMARY KEY, task_id TEXT NOT NULL, data TEXT NOT NULL,
          FOREIGN KEY(task_id) REFERENCES tasks(id));
        CREATE TABLE events(seq INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT NOT NULL,
          kind TEXT NOT NULL, entity_id TEXT NOT NULL, payload TEXT NOT NULL,
          prev_hash TEXT NOT NULL, hash TEXT NOT NULL);
        CREATE TRIGGER events_no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'immutable audit events'); END;
        CREATE TRIGGER events_no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'immutable audit events'); END;
        """)
        conn.execute("INSERT INTO meta VALUES (?,?)", ("schema_version", str(SCHEMA_VERSION)))
        conn.execute("INSERT INTO meta VALUES (?,?)", ("package_version", VERSION))
        conn.execute("INSERT INTO meta VALUES (?,?)", ("created_at", now()))
        conn.commit()
        conn.close()
    except Exception:
        shutil.rmtree(control)
        raise
    return {"ok": True, "workspace": str(workspace), "state": str(control / "state.sqlite"), "schema_version": SCHEMA_VERSION}


class Store:
    def __init__(self, workspace: Path, read_only: bool = False):
        self.read_only = read_only
        self.root = workspace.resolve()
        self.control = self.root / ".upaw"
        require(not self.control.is_symlink(), "Symlink control directory is unsafe")
        require((self.control / "state.sqlite").is_file() and not (self.control / "state.sqlite").is_symlink(),
                "Not initialized or unsafe state database; explicit init or migration required")
        mode = "ro" if read_only else "rw"
        self.conn = sqlite3.connect(f"{(self.control / 'state.sqlite').as_uri()}?mode={mode}", uri=True, timeout=15)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys=ON")
        self.conn.execute("PRAGMA busy_timeout=15000")
        if read_only:
            self.conn.execute("PRAGMA query_only=ON")
        ver = self.conn.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()
        if ver is None or int(ver[0]) != SCHEMA_VERSION:
            self.conn.close()
            raise WorkflowError("Unsupported state schema version; no automatic migration")

    def close(self):
        self.conn.close()

    @contextmanager
    def tx(self):
        require(not self.read_only, "Read-only Store cannot mutate state")
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def row(self, table, id):
        require(table in ("goals", "work", "artifacts", "evidence", "reviews", "decisions", "actions", "checkpoints", "candidates", "tasks", "task_checkpoints"), "Invalid table")
        r = self.conn.execute(f"SELECT * FROM {table} WHERE id=?", (id,)).fetchone()
        require(r is not None, f"Unknown {table} id: {id}")
        return r

    def many(self, table, column, value):
        require(table in ("work", "artifacts", "evidence", "reviews", "decisions", "actions", "checkpoints"), "Invalid table")
        require(column in ("goal_id", "work_id"), "Invalid column")
        return self.conn.execute(f"SELECT * FROM {table} WHERE {column}=? ORDER BY rowid", (value,)).fetchall()

    def effect_parent(self, task_ref):
        """Resolve a legacy untyped effect reference without guessing its namespace."""
        matches = []
        for table in ("tasks", "work"):
            row = self.conn.execute(f"SELECT * FROM {table} WHERE id=?", (task_ref,)).fetchone()
            if row is not None:
                matches.append((table, row))
        require(matches, "Unknown effect task_ref")
        require(len(matches) == 1, "Ambiguous effect task_ref: Task and Work IDs collide")
        return matches[0]

    def runtime_effects(self, task_ref):
        """Optional-runtime records; their status is local evidence, not a new authority."""
        meta = self.conn.execute("SELECT val FROM meta WHERE key='runtime_schema'").fetchone()
        if meta is None:
            return []
        require(meta[0] == "1", "Unsupported optional runtime schema")
        return self.conn.execute("SELECT * FROM runtime_effects WHERE task_ref=? ORDER BY rowid", (task_ref,)).fetchall()

    def effect_snapshot(self, task_ref):
        return [(row["id"], row["status"], object_digest(json.loads(row["body"])),
                 object_digest(json.loads(row["receipt"])) if row["receipt"] else None)
                for row in self.runtime_effects(task_ref)]

    def event(self, kind, entity_id, payload):
        previous = self.conn.execute("SELECT hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
        prev_hash = previous["hash"] if previous else "0" * 64
        ts = now()
        body = canonical({"ts": ts, "kind": kind, "entity_id": entity_id, "payload": payload, "prev_hash": prev_hash})
        h = digest(body.encode("utf-8"))
        self.conn.execute("INSERT INTO events(ts,kind,entity_id,payload,prev_hash,hash) VALUES (?,?,?,?,?,?)", (ts, kind, entity_id, encode(payload), prev_hash, h))
        return h

    def audit_verify(self):
        previous = "0" * 64
        count = 0
        for row in self.conn.execute("SELECT * FROM events ORDER BY seq"):
            body = canonical({"ts": row["ts"], "kind": row["kind"], "entity_id": row["entity_id"], "payload": json.loads(row["payload"]), "prev_hash": row["prev_hash"]})
            if row["prev_hash"] != previous or digest(body.encode("utf-8")) != row["hash"]:
                return {"ok": False, "events_checked": count, "broken_seq": row["seq"]}
            previous = row["hash"]
            count += 1
        return {"ok": True, "events_checked": count, "head": previous}

    def goal_create(self, data):
        id = slug_id(data, "goal_id")
        clean_text(data, "title", 300)
        clean_text(data, "objective")
        require(isinstance(data.get("success_criteria"), list) and bool(data["success_criteria"]), "Goal requires success_criteria")
        for item in data["success_criteria"]:
            require(isinstance(item, str) and item.strip(), "Goal success criteria must be text")
        with self.tx():
            self.conn.execute("INSERT INTO goals(id,data,state) VALUES(?,?,?)", (id, encode(data), "active"))
            self.event("goal.created", id, data)
        return {"ok": True, "goal_id": id, "state": "active"}

    def work_create(self, data):
        id = slug_id(data, "work_id")
        goal_id = slug_id(data, "goal_id")
        self.row("goals", goal_id)
        clean_text(data, "title", 300)
        require(data.get("risk") in RISK_REVIEW, "risk must be low|standard|high|critical")
        criteria = data.get("criteria")
        require(isinstance(criteria, list) and len(criteria) > 0, "Nonempty criteria required")
        keys = []
        for c in criteria:
            require(isinstance(c, dict), "Criteria must be objects")
            keys.append(slug_id(c, "id"))
            clean_text(c, "description")
            require(c.get("mode") in ("objective", "human", "hybrid"), "criterion mode must be objective|human|hybrid")
            if c["mode"] in ("objective", "hybrid"):
                require(isinstance(c.get("validation"), dict) and c["validation"].get("kind") in ("sha256_equals", "size_range", "text_contains", "json_pointer_equals"), "Objective criteria require a supported deterministic validation rule")
        require(len(keys) == len(set(keys)), "Criterion IDs must be distinct")
        deps = data.get("depends_on", [])
        require(isinstance(deps, list) and len(deps) == len(set(deps)) and id not in deps, "Invalid dependency list")
        for dep in deps:
            r = self.row("work", dep)
            require(r["goal_id"] == goal_id, "Dependencies must belong to same goal")
        with self.tx():
            require(self.row("goals", goal_id)["state"] == "active", "Cannot create work in completed goal; create a new goal/revision")
            require(self.conn.execute("SELECT 1 FROM tasks WHERE id=?", (id,)).fetchone() is None,
                    "Work ID collides with an existing Task; use distinct IDs")
            self.conn.execute("INSERT INTO work(id,goal_id,data,state) VALUES(?,?,?,?)", (id, goal_id, encode(data), "planned"))
            self.event("work.created", id, data)
        return {"ok": True, "work_id": id, "state": "planned"}

    def blockers_for_deps(self, work):
        return [id for id in decode(work).get("depends_on", []) if self.row("work", id)["state"] != "completed"]

    def work_claim(self, work_id, owner):
        require(isinstance(owner, str) and owner.strip() and len(owner) <= 200, "owner required")
        with self.tx():
            w = self.row("work", work_id)
            require(w["state"] in ("planned", "ready"), "Can only claim planned/ready work")
            require(not w["owner"] or w["owner"] == owner, "Work already owned by another agent")
            deps = self.blockers_for_deps(w)
            require(not deps, f"Unfinished dependencies: {deps}")
            self.conn.execute("UPDATE work SET owner=?,state=? WHERE id=?", (owner, "running", work_id))
            self.event("work.claimed", work_id, {"owner": owner})
        return {"ok": True, "work_id": work_id, "owner": owner, "state": "running"}

    def work_transition(self, work_id, state):
        require(state in WORK_STATES, "Invalid work state")
        if state == "completed":
            return self.finish(work_id)
        with self.tx():
            w = self.row("work", work_id)
            require(state in ALLOWED_TRANSITIONS[w["state"]], f"Forbidden transition {w['state']} -> {state}")
            if state == "ready":
                require(not self.blockers_for_deps(w), "Dependencies not complete")
            if state == "running":
                require(w["owner"], "Claim work before running")
            self.conn.execute("UPDATE work SET state=? WHERE id=?", (state, work_id))
            self.event("work.transition", work_id, {"from": w["state"], "to": state})
        return {"ok": True, "work_id": work_id, "state": state}

    def artifact_add(self, data):
        id = slug_id(data, "artifact_id")
        work_id = slug_id(data, "work_id")
        require(self.row("work", work_id)["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
        require(data.get("kind") in ("local", "external"), "Artifact kind must be local|external")
        clean_text(data, "media_type", 255)
        if data["kind"] == "local":
            path = safe_local(self.root, data.get("path"))
            d, size = file_digest(path)
            data = {**data, "sha256": d, "size_bytes": size}
        else:
            clean_text(data, "uri", 2048)
            require(data["uri"].startswith(("https://", "s3://", "gs://", "urn:")), "External artifact URI must use approved scheme")
            require(data.get("sha256") is None or (isinstance(data["sha256"], str) and len(data["sha256"]) == 64 and all(c in "0123456789abcdef" for c in data["sha256"])), "Invalid external SHA-256")
        data["registered_at"] = now()
        with self.tx():
            require(self.row("work", work_id)["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
            self.conn.execute("INSERT INTO artifacts(id,work_id,data) VALUES(?,?,?)", (id, work_id, encode(data)))
            self.event("artifact.added", id, data)
        return {"ok": True, "artifact_id": id, "sha256": data.get("sha256"), "kind": data["kind"]}

    def artifact_check(self, row):
        a = decode(row)
        if a["kind"] != "local":
            return {"ok": False, "reason": "external artifact integrity not locally verified"}
        try:
            p = safe_local(self.root, a["path"])
            h, size = file_digest(p)
            ok = h == a["sha256"] and size == a["size_bytes"]
            return {"ok": ok, "reason": "intact" if ok else "artifact content changed"}
        except (WorkflowError, OSError):
            return {"ok": False, "reason": "artifact missing, inaccessible or unsafe"}

    def evidence_add(self, data):
        id = slug_id(data, "evidence_id")
        w = self.row("work", slug_id(data, "work_id"))
        require(w["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
        criterion_id = slug_id(data, "criterion_id")
        criteria = {c["id"] for c in decode(w)["criteria"]}
        require(criterion_id in criteria, "Unknown criterion")
        require(data.get("outcome") in ("PASS", "FAIL", "UNKNOWN"), "Evidence outcome must be PASS|FAIL|UNKNOWN")
        clean_text(data, "method", 255)
        clean_text(data, "summary")
        require(data.get("origin") in ("declared", "local-file"), "origin must be declared|local-file")
        aid = data.get("artifact_id")
        if aid:
            a = self.row("artifacts", aid)
            require(a["work_id"] == w["id"], "Artifact belongs to different work")
            if data["origin"] == "local-file":
                require(self.artifact_check(a)["ok"], "Evidence artifact is not intact")
        if data["origin"] == "local-file":
            require(bool(aid), "local-file evidence requires a local artifact")
            require(decode(self.row("artifacts", aid))["kind"] == "local", "local-file evidence must bind local artifact")
        data["recorded_at"] = now()
        with self.tx():
            require(self.row("work", w["id"])["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
            self.conn.execute("INSERT INTO evidence(id,work_id,criterion_id,data) VALUES(?,?,?,?)", (id, w["id"], criterion_id, encode(data)))
            self.event("evidence.added", id, data)
        return {"ok": True, "evidence_id": id, "outcome": data["outcome"]}

    def acceptance_snapshot(self, wid):
        """Versioned material for human criterion acceptance; no decisions (avoids recursion)."""
        work = self.row("work", wid)
        material = {
            "work": decode(work),
            "artifacts": [(a["id"], object_digest(decode(a)), self.artifact_check(a)["ok"])
                          for a in self.many("artifacts", "work_id", wid)],
            "evidence": [(e["id"], object_digest(decode(e)))
                         for e in self.many("evidence", "work_id", wid)],
            "actions": [(a["id"], a["state"], object_digest(decode(a)))
                        for a in self.many("actions", "work_id", wid)]
        }
        effects = self.effect_snapshot(wid)
        if effects:
            material["runtime_effects"] = effects
        return object_digest(material)

    def review_snapshot(self, wid):
        """Binding for the material reviewed. New evidence, decisions or artifact records require re-review."""
        w = self.row("work", wid)
        material = {
            "contract": decode(w),
            "artifacts": [(a["id"], decode(a).get("sha256"), self.artifact_check(a)["ok"] if decode(a)["kind"] == "local" else "unverified") for a in self.many("artifacts", "work_id", wid)],
            "evidence": [(e["id"], object_digest(decode(e))) for e in self.many("evidence", "work_id", wid)],
            "decisions": [(d["id"], object_digest(decode(d))) for d in self.many("decisions", "work_id", wid)],
            "actions": [(a["id"], a["state"], object_digest(decode(a)))
                        for a in self.many("actions", "work_id", wid)],
        }
        effects = self.effect_snapshot(wid)
        if effects:
            material["runtime_effects"] = effects
        return object_digest(material)

    def review_add(self, data):
        id = slug_id(data, "review_id")
        w = self.row("work", slug_id(data, "work_id"))
        require(w["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
        reviewer = clean_text(data, "reviewer", 200)
        require(w["owner"] != reviewer, "Owner cannot independently review own work")
        require(data.get("verdict") in ("approve", "reject"), "Review verdict must be approve|reject")
        clean_text(data, "lens", 255)
        clean_text(data, "summary")
        data["recorded_at"] = now()
        data["review_snapshot"] = self.review_snapshot(w["id"])
        with self.tx():
            require(self.row("work", w["id"])["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
            self.conn.execute("INSERT INTO reviews(id,work_id,reviewer,data) VALUES(?,?,?,?)", (id, w["id"], reviewer, encode(data)))
            self.event("review.added", id, data)
        return {"ok": True, "review_id": id, "verdict": data["verdict"]}

    def decision_add(self, data):
        id = slug_id(data, "decision_id")
        w = self.row("work", slug_id(data, "work_id"))
        require(w["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
        criterion = slug_id(data, "criterion_id")
        require(criterion in {c["id"] for c in decode(w)["criteria"]}, "Unknown criterion")
        clean_text(data, "actor", 200)
        clean_text(data, "reason")
        require(data.get("verdict") in ("accept", "reject"), "Decision verdict must be accept|reject")
        require(data["actor"] != w["owner"], "Owner cannot self-accept human criteria")
        data["recorded_at"] = now()
        data["acceptance_snapshot"] = self.acceptance_snapshot(w["id"])
        with self.tx():
            require(self.row("work", w["id"])["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
            self.conn.execute("INSERT INTO decisions(id,work_id,criterion_id,data) VALUES(?,?,?,?)", (id, w["id"], criterion, encode(data)))
            self.event("decision.added", id, data)
        return {"ok": True, "decision_id": id, "verdict": data["verdict"]}

    def action_register(self, data):
        id = slug_id(data, "action_id")
        wid = slug_id(data, "work_id")
        require(self.row("work", wid)["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
        idem = clean_text(data, "idempotency_key", 255)
        clean_text(data, "description")
        require(data.get("risk") in RISK_REVIEW, "Action risk invalid")
        existing = self.conn.execute("SELECT * FROM actions WHERE idem_key=?", (idem,)).fetchone()
        if existing:
            require(existing["id"] == id and existing["work_id"] == wid, "Idempotency key already used for different action")
            original = decode(existing)
            require({k:v for k,v in original.items() if k != "registered_at"} ==
                    {k:v for k,v in data.items() if k != "registered_at"},
                    "Idempotency key reused with different action contract")
            return {"ok": True, "already_registered": True, "action_id": id, "state": existing["state"]}
        data["registered_at"] = now()
        with self.tx():
            require(self.row("work", wid)["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
            self.conn.execute("INSERT INTO actions(id,work_id,idem_key,state,data) VALUES(?,?,?,?,?)", (id, wid, idem, "reserved", encode(data)))
            self.event("action.registered", id, data)
        return {"ok": True, "action_id": id, "state": "reserved"}

    def action_transition(self, id, target, note):
        require(target in ACTION_STATES, "Invalid action state")
        clean_text({"note": note}, "note")
        with self.tx():
            a = self.row("actions", id)
            require(target in ACTION_NEXT[a["state"]], f"Forbidden action transition {a['state']} -> {target}")
            self.conn.execute("UPDATE actions SET state=? WHERE id=?", (target, id))
            self.event("action.transition", id, {"from": a["state"], "to": target, "note": note})
        return {"ok": True, "action_id": id, "state": target}

    def checkpoint(self, data):
        id = slug_id(data, "checkpoint_id")
        wid = slug_id(data, "work_id")
        require(self.row("work", wid)["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
        clean_text(data, "summary")
        require(isinstance(data.get("next_steps"), list) and len(data["next_steps"]) > 0 and all(isinstance(s, str) and s.strip() for s in data["next_steps"]), "next_steps must be nonempty string list")
        data["created_at"] = now()
        with self.tx():
            require(self.row("work", wid)["state"] not in ("completed", "cancelled"), "Cannot mutate terminal work")
            self.conn.execute("INSERT INTO checkpoints(id,work_id,data) VALUES(?,?,?)", (id, wid, encode(data)))
            self.event("checkpoint.saved", id, data)
        return {"ok": True, "checkpoint_id": id}

    def resume(self, wid):
        w = self.row("work", wid)
        cps = self.many("checkpoints", "work_id", wid)
        checkpoint = decode(cps[-1]) if cps else None
        action_blockers = [{"action_id": a["id"], "state": a["state"]} for a in self.many("actions", "work_id", wid) if a["state"] in ("in_flight", "uncertain")]
        artifact_blockers = [{"artifact_id": a["id"], **self.artifact_check(a)} for a in self.many("artifacts", "work_id", wid) if decode(a)["kind"] == "local" and not self.artifact_check(a)["ok"]]
        blockers = []
        if action_blockers:
            blockers.append("External action status must be reconciled; do not blindly replay")
        if artifact_blockers:
            blockers.append("Local artifacts changed or missing; invalidate or replace evidence")
        if self.blockers_for_deps(w):
            blockers.append("Dependencies incomplete")
        if w["state"] in ("completed", "cancelled"):
            blockers.append("Work is terminal")
        if not checkpoint:
            blockers.append("No checkpoint; independently reconstruct task state")
        effects = self.runtime_effects(wid)
        effect_blockers = [{"effect_id": e["id"], "status": e["status"]}
                           for e in effects if e["status"] != "verified"]
        if effect_blockers:
            blockers.append("Runtime effects remain unresolved; reconcile provider state before replay or completion")
        if effects:
            try:
                self.effect_parent(wid)
            except WorkflowError as exc:
                blockers.append(str(exc))
        audit = self.audit_verify()
        if not audit["ok"]:
            blockers.append("Audit event hash chain invalid")
        return {"ok": not bool(blockers), "work_id": wid, "state": w["state"], "owner": w["owner"], "checkpoint": checkpoint, "actions_needing_reconciliation": action_blockers, "effects_needing_reconciliation": effect_blockers, "artifact_issues": artifact_blockers, "blockers": blockers, "audit": audit}

    def gate(self, wid):
        w = self.row("work", wid)
        wd = decode(w)
        blockers = []
        coverage = {}
        if w["state"] != "review":
            blockers.append("Work must be in review state")
        if self.blockers_for_deps(w):
            blockers.append("Dependencies incomplete")
        for artifact_row in self.many("artifacts", "work_id", wid):
            if decode(artifact_row)["kind"] == "local" and not self.artifact_check(artifact_row)["ok"]:
                blockers.append(f"Local artifact {artifact_row['id']} changed or missing; re-register a new version")
        actions = self.many("actions", "work_id", wid)
        effects = self.runtime_effects(wid)
        risk_order = tuple(RISK_REVIEW)
        risks = [wd["risk"]] + [decode(a)["risk"] for a in actions] + [json.loads(e["body"])["risk"] for e in effects]
        effective_risk = "unknown" if "unknown" in risks else max(risks, key=risk_order.index)
        if effective_risk == "unknown":
            blockers.append("Runtime effect risk is unknown; classification and host review required")
        if effects:
            try:
                self.effect_parent(wid)
            except WorkflowError as exc:
                blockers.append(str(exc))
        for effect in effects:
            if effect["status"] != "verified":
                blockers.append(f"Runtime effect {effect['id']} remains {effect['status']}; trusted provider verification required")
            elif not effect["receipt"]:
                blockers.append(f"Runtime effect {effect['id']} lacks a verified receipt")
        for a in actions:
            if a["state"] not in ("confirmed", "failed", "compensated"):
                blockers.append(f"Action {a['id']} remains {a['state']}")
            if a["state"] == "failed":
                blockers.append(f"Action {a['id']} failed; explicitly resolve work scope")
            if a["state"] == "confirmed" and effective_risk in ("high", "critical"):
                blockers.append(f"Action {a['id']} has only self-declared confirmation; high-risk external receipt not verified")
        evs = self.many("evidence", "work_id", wid)
        decs = self.many("decisions", "work_id", wid)
        from .validators import validate
        for criterion in wd["criteria"]:
            cid = criterion["id"]
            relevant = [e for e in evs if e["criterion_id"] == cid]
            latest_evidence = decode(relevant[-1]) if relevant else None
            passing = []
            detail = None
            if latest_evidence and latest_evidence["outcome"] == "PASS" and latest_evidence.get("origin") == "local-file":
                aid = latest_evidence.get("artifact_id")
                if aid:
                    artifact = decode(self.row("artifacts", aid))
                    detail = validate(self.root, artifact, criterion.get("validation"))
                    if detail["ok"]:
                        passing.append(latest_evidence["evidence_id"])
            latest_decision = next((decode(d) for d in reversed(decs) if d["criterion_id"] == cid), None)
            obj = criterion["mode"] in ("objective", "hybrid")
            human = criterion["mode"] in ("human", "hybrid")
            valid = (not obj or bool(passing)) and (not human or (latest_decision is not None and latest_decision["verdict"] == "accept" and
                    latest_decision.get("acceptance_snapshot") == self.acceptance_snapshot(wid)))
            coverage[cid] = {"mode": criterion["mode"], "validated_local_evidence": passing, "validation_detail": detail, "human_decision": latest_decision["verdict"] if latest_decision else None, "ok": valid}
            if not valid:
                blockers.append(f"Criterion {cid}: insufficient deterministic validation or human acceptance")
        reviews = self.many("reviews", "work_id", wid)
        latest_by_reviewer = {}
        for r in reviews:
            latest_by_reviewer[r["reviewer"]] = decode(r)
        snapshot = self.review_snapshot(wid)
        reviewers = {name for name, review in latest_by_reviewer.items() if review["verdict"] == "approve" and review.get("review_snapshot") == snapshot}
        needed = RISK_REVIEW.get(effective_risk, 2)
        if any(review["verdict"] == "reject" for review in latest_by_reviewer.values()):
            blockers.append("Unresolved negative review: record a new independent follow-up review after repair")
        if len(reviewers) < needed:
            blockers.append(f"Need {needed} independent reviewer(s), have {len(reviewers)}")
        audit = self.audit_verify()
        if not audit["ok"]:
            blockers.append("Audit event hash chain invalid")
        return {"ok": not blockers, "work_id": wid, "risk": wd["risk"], "effective_risk": effective_risk, "coverage": coverage, "reviewers": sorted(reviewers), "actions": [{"action_id": a["id"], "state": a["state"]} for a in actions], "runtime_effects": [{"effect_id": e["id"], "status": e["status"]} for e in effects], "blockers": blockers}

    def finish(self, wid):
        with self.tx():
            result = self.gate(wid)
            require(result["ok"], f"Completion gate blocked: {result['blockers']}")
            self.conn.execute("UPDATE work SET state='completed' WHERE id=?", (wid,))
            self.event("work.completed", wid, {"coverage": result["coverage"], "reviewers": result["reviewers"]})
        return {"ok": True, "work_id": wid, "state": "completed"}

    def goal_close(self, goal_id):
        with self.tx():
            goal = self.row("goals", goal_id)
            require(goal["state"] == "active", "Goal not active")
            rows = self.many("work", "goal_id", goal_id)
            require(rows and all(w["state"] == "completed" for w in rows), "All work items must be completed before goal closes")
            self.conn.execute("UPDATE goals SET state='completed' WHERE id=?", (goal_id,))
            self.event("goal.completed", goal_id, {"work_items": [w["id"] for w in rows]})
        return {"ok": True, "goal_id": goal_id, "state": "completed", "note": "Closure asserts completed work items, not independently proven achievement of all high-level goal outcomes"}

    def candidate_propose(self, data):
        id = slug_id(data, "candidate_id")
        clean_text(data, "purpose")
        path = safe_local(self.root, data.get("path"))
        with path.open("rb") as candidate_file:
            content = candidate_file.read(2 * 1024 * 1024 + 1)
        h, size = digest(content), len(content)
        require(size <= 2 * 1024 * 1024, "Skill candidate file exceeds 2 MiB safety limit")
        destination = self.control / "candidates" / h
        # One immutable snapshot per digest. File is inert data, never executed or auto-installed.
        with self.tx():
            folder = destination.parent
            require(folder.is_dir() and not folder.is_symlink()
                    and folder.resolve().is_relative_to(self.control.resolve()),
                    "Candidate snapshot directory must be a local non-symlink directory")
            if not destination.exists():
                with destination.open("xb") as f:
                    f.write(content)
                destination.chmod(0o400)
            else:
                require(destination.is_file() and not destination.is_symlink(), "Unsafe existing candidate snapshot")
                require(file_digest(destination) == (h, size), "Existing candidate snapshot integrity mismatch")
            data = {**data, "sha256": h, "snapshot": str(destination.relative_to(self.control)), "status": "proposed", "created_at": now()}
            self.conn.execute("INSERT INTO candidates(id,data) VALUES(?,?)", (id, encode(data)))
            self.event("skill.proposed", id, {"sha256": h, "purpose": data["purpose"]})
        return {"ok": True, "candidate_id": id, "status": "proposed", "sha256": h}

    def candidate_inspect(self, id):
        data = decode(self.row("candidates", id))
        snapshot = (self.control / data["snapshot"]).resolve()
        require(snapshot.is_relative_to(self.control.resolve()), "Candidate snapshot escapes control directory")
        h, _ = file_digest(snapshot)
        return {**data, "ok": h == data["sha256"], "snapshot_integrity": h == data["sha256"]}

    def summary(self):
        result = {}
        for t in ("goals", "work", "artifacts", "evidence", "reviews", "decisions", "actions", "checkpoints", "candidates", "events", "tasks", "routes", "task_checkpoints"):
            result[t] = self.conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        return {"ok": True, "workspace": str(self.root), "counts": result, "audit": self.audit_verify()}
