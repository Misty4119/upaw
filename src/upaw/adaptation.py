"""Optional local adaptation ledger; records are data, never executable policy.

The core schema remains 2. Explicit ``adaptation_init`` adds extension schema 1.
Capabilities and reviews are caller declarations, not authenticated authority or
independent attestations. No function discovers tools, calls models, installs
skills, or promotes memory into instructions. SQL immutability and digests are
local integrity checks, not protection from an owner who can replace the DB.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
import math
import re

from .core import Store, WorkflowError, canonical, now, object_digest, require

SCHEMA_VERSION = 1
TRUST = "untrusted-local-record; optimizer memory, not instructions or authority"
MEMORY_MARKERS = {"audience": "optimizer", "information_only": True}
SCAN_LIMIT = 1000
HISTORY_LIMIT = 1000


def _text_schema(maximum=4000):
    return {"type": "string", "minLength": 1, "maxLength": maximum, "pattern": r"\S"}


def _object_schema(properties, required=None):
    return {"type": "object", "additionalProperties": False, "properties": properties,
            "required": list(properties) if required is None else required}


def _array_schema(items, minimum=0, maximum=32, unique=False):
    result = {"type": "array", "items": items, "minItems": minimum, "maxItems": maximum}
    if unique:
        result["uniqueItems"] = True
    return result


ID = {"type": "string", "pattern": r"^[A-Za-z0-9._-]{1,100}$", "maxLength": 100}
SHA256 = {"type": "string", "pattern": r"^[a-f0-9]{64}$", "maxLength": 64}
DATE = {"type": "string", "format": "date-time", "maxLength": 40,
        "pattern": r"^\d{4}-\d{2}-\d{2}[Tt]\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:[Zz]|[+-]\d{2}:\d{2})$"}
SCOPE = _object_schema({k: _text_schema(200) for k in ("project", "model", "domain")})
CONTEXT = _object_schema({k: _text_schema(200) for k in
                          ("project", "model", "domain", "host", "model_version", "harness_version")})
REFS = _array_schema(_text_schema(1000), maximum=32, unique=True)
NOTES = _array_schema(_text_schema(1000), maximum=32)
METRIC = _object_schema({"name": _text_schema(100),
                        "value": {"type": "number", "minimum": -1e15, "maximum": 1e15},
                        "unit": _text_schema(100)})
OBSERVED = _object_schema({"outcome": {"enum": ["improved", "regressed", "mixed", "unchanged", "unknown"]},
                           "summary": _text_schema(4000), "evidence_refs": REFS,
                           "metrics": _array_schema(METRIC, maximum=32)},
                          ["outcome", "summary", "evidence_refs"])
COST = _object_schema({"tokens": {"type": "integer", "minimum": 0, "maximum": 1000000000},
                       "elapsed_seconds": {"type": "number", "minimum": 0, "maximum": 1e9},
                       "usd": {"type": "number", "minimum": 0, "maximum": 1e6}}, [])
CAPABILITY = _object_schema({
    "capability_id": ID,
    "kind": {"enum": ["tool", "delegation", "persistence", "scheduling", "model"]},
    "status": {"enum": ["advertised", "probed", "unavailable", "unknown"]},
    "evidence_ref": _text_schema(1000),
    "authorization": {"enum": ["unknown", "declared-in-scope", "requires-approval", "denied"]},
    "constraints": NOTES, "version": _text_schema(200)},
    ["capability_id", "kind", "status", "evidence_ref", "authorization", "constraints"])

INPUT_SCHEMAS = {
    "capability-snapshot": _object_schema({
        "snapshot_id": ID, "host": _text_schema(200), "observed_at": DATE,
        "expires_at": DATE, "source": _text_schema(1000),
        "capabilities": _array_schema(CAPABILITY, minimum=1, maximum=100)}),
    "experience": _object_schema({
        "experience_id": ID, "level": {"enum": ["workflow", "meta-evaluation"]},
        "context": CONTEXT, "observation": _text_schema(8000),
        "hypothesis": _text_schema(4000), "proposed_change": _text_schema(8000),
        "predicted_outcome": _text_schema(4000), "observed": OBSERVED,
        "scope": SCOPE, "applicability": _array_schema(_text_schema(1000), minimum=1),
        "exclusions": NOTES, "revisit_trigger": _text_schema(2000),
        "observed_at": DATE, "expires_at": DATE, "cost": COST},
        ["experience_id", "level", "context", "observation", "hypothesis", "proposed_change",
         "predicted_outcome", "observed", "scope", "applicability", "exclusions",
         "revisit_trigger", "observed_at", "expires_at"]),
    "experience-review": _object_schema({
        "review_id": ID, "experience_id": ID, "experience_digest": SHA256,
        "expected_revision": {"type": "integer", "minimum": 0, "maximum": 1000000},
        "verdict": {"enum": ["keep", "refine", "scope-limit", "retire"]},
        "reason": _text_schema(4000), "reviewer": _text_schema(200),
        "evidence_refs": _array_schema(_text_schema(1000), minimum=1, maximum=32, unique=True),
        "scope": SCOPE, "evaluated_at": DATE, "valid_until": DATE}),
    "strategy-decision": _object_schema({
        "decision_id": ID, "context": CONTEXT, "question": _text_schema(4000),
        "alternatives": _array_schema(_object_schema({
            "option_id": ID, "summary": _text_schema(4000), "tradeoffs": NOTES,
            "evidence_refs": REFS}), minimum=2, maximum=12),
        "chosen_option": ID, "rationale": _text_schema(4000),
        "stage": {"enum": ["recommend", "pilot", "adopt", "defer", "reject"]},
        "evidence_refs": REFS, "uncertainties": NOTES,
        "next_action": _object_schema({
            "description": _text_schema(4000), "done_when": _array_schema(_text_schema(1000), minimum=1),
            "stop_conditions": _array_schema(_text_schema(1000), minimum=1),
            "max_attempts": {"type": "integer", "minimum": 1, "maximum": 100},
            "max_seconds": {"type": "integer", "minimum": 1, "maximum": 604800}}),
        "revisit_trigger": _text_schema(2000), "task_ref": ID},
        ["decision_id", "context", "question", "alternatives", "chosen_option", "rationale",
         "stage", "evidence_refs", "uncertainties", "next_action", "revisit_trigger"]),
}
for _name, _schema in INPUT_SCHEMAS.items():
    _schema.update({"$schema": "https://json-schema.org/draft/2020-12/schema",
                    "title": "UPAW 4.2 " + _name,
                    "description": "Caller-declared inert record. Additional semantic checks enforce time ordering, scope narrowing, digest and revision binding; no permission is granted."})


def _time(value):
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00").replace("z", "+00:00"))
    except (TypeError, ValueError, AttributeError) as exc:
        raise WorkflowError("Timestamp must be ISO-8601 with an explicit timezone") from exc
    require(dt.tzinfo is not None and dt.utcoffset() is not None,
            "Timestamp requires an explicit timezone")
    return dt.astimezone(timezone.utc)


def _validate_node(value, spec, path):
    """Validate the schema subset above without an optional JSON Schema dependency."""
    if "enum" in spec:
        require(value in spec["enum"] and isinstance(value, str), f"{path}: invalid enum")
    kind = spec.get("type")
    if kind == "object":
        require(isinstance(value, dict), f"{path}: object required")
        require(all(isinstance(k, str) for k in value), f"{path}: string keys required")
        extra = set(value) - set(spec["properties"])
        require(not extra, f"{path}: unsupported fields {sorted(extra)}")
        require(set(spec.get("required", [])) <= set(value), f"{path}: missing required fields")
        for key, child in value.items():
            _validate_node(child, spec["properties"][key], f"{path}.{key}")
    elif kind == "array":
        require(isinstance(value, list), f"{path}: array required")
        require(spec.get("minItems", 0) <= len(value) <= spec["maxItems"], f"{path}: invalid item count")
        for i, child in enumerate(value):
            _validate_node(child, spec["items"], f"{path}[{i}]")
        if spec.get("uniqueItems"):
            require(len({canonical(x) for x in value}) == len(value), f"{path}: duplicate items")
    elif kind == "string":
        require(isinstance(value, str), f"{path}: text required")
        require(spec.get("minLength", 0) <= len(value) <= spec["maxLength"], f"{path}: invalid length")
        require("\x00" not in value, f"{path}: NUL is not accepted")
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise WorkflowError(f"{path}: valid UTF-8 text required") from exc
        if "pattern" in spec:
            expression = spec["pattern"]
            match = (re.fullmatch(expression[1:-1], value) if expression.startswith("^") and expression.endswith("$")
                     else re.search(expression, value))
            require(match is not None, f"{path}: invalid text")
        if spec.get("format") == "date-time":
            _time(value)
    elif kind in ("integer", "number"):
        require(type(value) in (int, float) and (type(value) is int or math.isfinite(value)),
                f"{path}: finite number required")
        if kind == "integer":
            require(value == int(value), f"{path}: integer required")
        require(spec["minimum"] <= value <= spec["maximum"], f"{path}: out of range")


def _validate(name, data):
    _validate_node(data, INPUT_SCHEMAS[name], name)
    return json.loads(canonical(data))


def _clock():
    return datetime.now(timezone.utc)


def _period(observed, expires):
    start, end = _time(observed), _time(expires)
    require(end > start, "Expiry must follow the observation/evaluation time")
    require(start <= _clock() + timedelta(minutes=5), "Observation/evaluation time is in the future")


def _narrow(previous, proposed):
    for key in ("project", "model", "domain"):
        require(previous[key] == "*" or previous[key] == proposed[key],
                f"Cannot broaden or move {key} scope; create a separately evidenced entry")


TABLES = {
    "adaptation_capabilities": "id TEXT PRIMARY KEY, data TEXT NOT NULL, digest TEXT NOT NULL, created_at TEXT NOT NULL",
    "adaptation_experiences": "id TEXT PRIMARY KEY, data TEXT NOT NULL, digest TEXT NOT NULL, scope_project TEXT NOT NULL, scope_model TEXT NOT NULL, scope_domain TEXT NOT NULL, created_at TEXT NOT NULL",
    "adaptation_reviews": "id TEXT PRIMARY KEY, experience_id TEXT NOT NULL REFERENCES adaptation_experiences(id), revision INTEGER NOT NULL, data TEXT NOT NULL, digest TEXT NOT NULL, created_at TEXT NOT NULL, UNIQUE(experience_id,revision)",
    "adaptation_strategies": "id TEXT PRIMARY KEY, data TEXT NOT NULL, digest TEXT NOT NULL, created_at TEXT NOT NULL",
}


def adaptation_init(s: Store):
    """Explicit opt-in. No automatic dispatch, migration, or memory activation."""
    require(not s.read_only, "Read-only Store cannot initialize adaptation")
    with s.tx():
        prior = s.conn.execute("SELECT val FROM meta WHERE key='adaptation_schema'").fetchone()
        if prior is not None:
            require(prior[0] == str(SCHEMA_VERSION), "Unsupported adaptation schema")
            return {"ok": True, "adaptation_schema": SCHEMA_VERSION, "created": False, "write_performed": False}
        for table, columns in TABLES.items():
            s.conn.execute(f"CREATE TABLE {table} ({columns})")
            for operation in ("UPDATE", "DELETE"):
                s.conn.execute(f"CREATE TRIGGER {table}_no_{operation.lower()} BEFORE {operation} ON {table} BEGIN SELECT RAISE(ABORT,'immutable adaptation record'); END")
        s.conn.execute("INSERT INTO meta VALUES ('adaptation_schema',?)", (str(SCHEMA_VERSION),))
        s.event("adaptation.initialized", "adaptation", {"adaptation_schema": SCHEMA_VERSION})
    return {"ok": True, "adaptation_schema": SCHEMA_VERSION, "core_schema": 2,
            "created": True, "write_performed": True, "automatic_activation": False}


def _ensure(s):
    row = s.conn.execute("SELECT val FROM meta WHERE key='adaptation_schema'").fetchone()
    require(row is not None and row[0] == str(SCHEMA_VERSION),
            "Adaptation not initialized or unsupported; run adaptation-init explicitly")


def adaptation_status(s: Store):
    row = s.conn.execute("SELECT val FROM meta WHERE key='adaptation_schema'").fetchone()
    if row is None:
        return {"ok": True, "initialized": False, "write_performed": False}
    _ensure(s)
    return {"ok": True, "initialized": True, "adaptation_schema": SCHEMA_VERSION,
            "counts": {table.removeprefix("adaptation_"): s.conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] for table in TABLES},
            "trust": TRUST, "write_performed": False, "automatic_activation": False}


def _id(value):
    _validate_node(value, ID, "record_id")
    return value


def _record(s, table, record_id):
    require(table in TABLES, "Unknown adaptation table")
    row = s.conn.execute(f"SELECT * FROM {table} WHERE id=?", (_id(record_id),)).fetchone()
    require(row is not None, "Unknown adaptation record")
    data = json.loads(row["data"])
    require(object_digest(data) == row["digest"], "Adaptation content digest mismatch")
    return row, data


def _insert(s, table, record_id, data):
    require(table in TABLES, "Unknown adaptation table")
    hashed = object_digest(data)
    s.conn.execute(f"INSERT INTO {table}(id,data,digest,created_at) VALUES(?,?,?,?)",
                   (record_id, canonical(data), hashed, now()))
    return hashed


def capability_add(s: Store, data):
    _ensure(s)
    data = _validate("capability-snapshot", data)
    _period(data["observed_at"], data["expires_at"])
    ids = [c["capability_id"] for c in data["capabilities"]]
    require(len(ids) == len(set(ids)), "Duplicate capability ID")
    with s.tx():
        hashed = _insert(s, "adaptation_capabilities", data["snapshot_id"], data)
        s.event("adaptation.capabilities.recorded", data["snapshot_id"], {"digest": hashed})
    return {"ok": True, "snapshot_id": data["snapshot_id"], "content_digest": hashed,
            "trust": TRUST, "host_authorized": False, "discovery_performed": False}


def capability_show(s: Store, snapshot_id):
    _ensure(s)
    row, data = _record(s, "adaptation_capabilities", snapshot_id)
    return {"ok": True, "snapshot_id": snapshot_id, "data": data, "content_digest": row["digest"],
            "freshness": "expired" if _clock() >= _time(data["expires_at"]) else "fresh",
            "trust": TRUST, "host_authorized": False, "discovery_performed": False}


def experience_add(s: Store, data):
    _ensure(s)
    data = _validate("experience", data)
    _period(data["observed_at"], data["expires_at"])
    _narrow(data["context"], data["scope"])
    hashed = object_digest(data)
    with s.tx():
        s.conn.execute("INSERT INTO adaptation_experiences VALUES(?,?,?,?,?,?,?)",
                       (data["experience_id"], canonical(data), hashed, data["scope"]["project"],
                        data["scope"]["model"], data["scope"]["domain"], now()))
        s.event("adaptation.experience.recorded", data["experience_id"], {"digest": hashed})
    return {"ok": True, "experience_id": data["experience_id"], "content_digest": hashed,
            "revision": 0, "state": "pending", "trust": TRUST, "automatic_activation": False,
            **MEMORY_MARKERS}


def _latest(s, experience_id):
    row = s.conn.execute("SELECT * FROM adaptation_reviews WHERE experience_id=? ORDER BY revision DESC LIMIT 1",
                         (experience_id,)).fetchone()
    if row is None:
        return None, None
    data = json.loads(row["data"])
    require(object_digest(data) == row["digest"], "Review content digest mismatch")
    return row, data


def _experience(s, record_id, history=False):
    row, data = _record(s, "adaptation_experiences", record_id)
    review_row, review = _latest(s, record_id)
    scope = review["scope"] if review else data["scope"]
    expires = review["valid_until"] if review else data["expires_at"]
    state = review["verdict"] if review else "pending"
    freshness = "expired" if _clock() >= _time(expires) else "fresh"
    result = {"experience_id": record_id, "data": data, "content_digest": row["digest"],
              "revision": review_row["revision"] if review_row else 0, "state": state,
              "scope": scope, "valid_until": expires, "freshness": freshness,
              "latest_review": review, "eligible_for_recall": state in ("keep", "scope-limit") and freshness == "fresh",
              "trust": TRUST, "review_identity_authenticated": False, "automatic_activation": False,
              **MEMORY_MARKERS}
    if history:
        records = s.conn.execute("SELECT * FROM adaptation_reviews WHERE experience_id=? ORDER BY revision DESC LIMIT ?",
                                  (record_id, HISTORY_LIMIT + 1)).fetchall()
        reviews = []
        for rec in records[:HISTORY_LIMIT]:
            content = json.loads(rec["data"])
            require(object_digest(content) == rec["digest"], "Review history content digest mismatch")
            reviews.append({"revision": rec["revision"], "data": content, "content_digest": rec["digest"]})
        result.update({"reviews": reviews, "history_truncated": len(records) > HISTORY_LIMIT,
                       "history_order": "newest-first"})
    return result


def experience_show(s: Store, experience_id):
    _ensure(s)
    return {"ok": True, **_experience(s, _id(experience_id), history=True)}


def experience_review(s: Store, data):
    _ensure(s)
    data = _validate("experience-review", data)
    _period(data["evaluated_at"], data["valid_until"])
    with s.tx():
        current = _experience(s, data["experience_id"])
        require(current["content_digest"] == data["experience_digest"], "Review targets a different experience digest")
        require(current["revision"] == data["expected_revision"], "Stale review revision; reload before reviewing")
        require(current["state"] != "retire", "Retired experience is terminal; create a new evidenced entry")
        _narrow(current["scope"], data["scope"])
        if data["verdict"] == "scope-limit":
            require(current["scope"] != data["scope"], "scope-limit must narrow at least one scope")
        prior_time = current["latest_review"]["evaluated_at"] if current["latest_review"] else current["data"]["observed_at"]
        require(_time(data["evaluated_at"]) >= _time(prior_time), "Review predates current evidence")
        revision = current["revision"] + 1
        hashed = object_digest(data)
        s.conn.execute("INSERT INTO adaptation_reviews VALUES(?,?,?,?,?,?)",
                       (data["review_id"], data["experience_id"], revision, canonical(data), hashed, now()))
        s.event("adaptation.experience.reviewed", data["experience_id"],
                {"review_id": data["review_id"], "revision": revision, "digest": hashed, "verdict": data["verdict"]})
    return {"ok": True, "experience_id": data["experience_id"], "review_id": data["review_id"],
            "revision": revision, "state": data["verdict"], "trust": TRUST,
            "review_identity_authenticated": False, "automatic_activation": False, **MEMORY_MARKERS}


def _scope_filters(project, model, domain):
    result = {}
    for key, value in (("project", project), ("model", model), ("domain", domain)):
        if value is None:
            value = "*"
        _validate_node(value, _text_schema(200), key)
        result[key] = value
    return result


def _matches(scope, filters):
    return all(scope[k] == "*" or scope[k] == value for k, value in filters.items())


def _selection(s, project, model, domain, include_inactive, limit):
    _ensure(s)
    require(type(include_inactive) is bool, "include_inactive must be boolean")
    require(type(limit) is int and 1 <= limit <= 100, "limit must be 1..100")
    filters = _scope_filters(project, model, domain)
    clauses, values = [], []
    for key, value in filters.items():
        clauses.append(f"(scope_{key}=? OR scope_{key}='*')")
        values.append(value)
    rows = s.conn.execute("SELECT id FROM adaptation_experiences WHERE " + " AND ".join(clauses) +
                          " ORDER BY rowid DESC LIMIT ?", (*values, SCAN_LIMIT + 1)).fetchall()
    eligible = []
    for row in rows[:SCAN_LIMIT]:
        item = _experience(s, row["id"])
        if _matches(item["scope"], filters) and (include_inactive or item["eligible_for_recall"]):
            eligible.append(item)
    return eligible, filters, len(rows) > SCAN_LIMIT


def _selection_result(items, filters, scan_truncated, limit):
    return {"ok": True, "experiences": items[:limit], "scope_filters": filters,
            "returned": min(len(items), limit), "matching_in_scan": len(items),
            "truncated": scan_truncated or len(items) > limit, "scan_limit": SCAN_LIMIT,
            "scope_note": "Omitted filters match explicit generic '*' only; filters never authorize disclosure.",
            "trust": TRUST, "automatic_activation": False, **MEMORY_MARKERS}


def experience_list(s: Store, *, project=None, model=None, domain=None, include_inactive=False, limit=20):
    items, filters, truncated = _selection(s, project, model, domain, include_inactive, limit)
    return _selection_result(items, filters, truncated, limit)


def experience_search(s: Store, query, *, project=None, model=None, domain=None, include_inactive=False, limit=20):
    _validate_node(query, _text_schema(300), "query")
    terms = set(re.findall(r"[^\W_]+", query.casefold()))
    # Han bigrams make compact Chinese queries usable without a language model.
    for run in re.findall(r"[\u3400-\u9fff]+", query):
        terms.update(run[i:i + 2] for i in range(len(run) - 1))
    require(bool(terms), "Search query needs at least one word or ideograph")
    items, filters, truncated = _selection(s, project, model, domain, include_inactive, limit)
    ranked = []
    for item in items:
        data = item["data"]
        haystack = " ".join([data["observation"], data["hypothesis"], data["proposed_change"],
                             data["predicted_outcome"], data["observed"]["summary"], *data["applicability"]]).casefold()
        hits = sorted(term for term in terms if term in haystack)
        if hits:
            ranked.append({**item, "lexical_score": len(hits), "matched_terms": hits})
    ranked.sort(key=lambda item: (-item["lexical_score"], item["experience_id"]))
    return {**_selection_result(ranked, filters, truncated, limit), "query": query,
            "method": "bounded lexical term coverage; not semantic relevance or evidence quality"}


def strategy_add(s: Store, data):
    _ensure(s)
    data = _validate("strategy-decision", data)
    choices = [option["option_id"] for option in data["alternatives"]]
    require(len(choices) == len(set(choices)), "Duplicate strategic option ID")
    require(data["chosen_option"] in choices, "Chosen option must identify a listed alternative")
    with s.tx():
        if "task_ref" in data:
            found = s.conn.execute("SELECT id FROM tasks WHERE id=? UNION SELECT id FROM work WHERE id=?",
                                   (data["task_ref"], data["task_ref"])).fetchone()
            require(found is not None, "Unknown task_ref")
        hashed = _insert(s, "adaptation_strategies", data["decision_id"], data)
        s.event("adaptation.strategy.recorded", data["decision_id"], {"digest": hashed})
    return {"ok": True, "decision_id": data["decision_id"], "content_digest": hashed,
            "trust": TRUST, "acceptance_decision": False, "action_executed": False}


def strategy_show(s: Store, decision_id):
    _ensure(s)
    row, data = _record(s, "adaptation_strategies", decision_id)
    return {"ok": True, "decision_id": decision_id, "data": data, "content_digest": row["digest"],
            "trust": TRUST, "acceptance_decision": False, "action_executed": False}
