"""Bounded collaboration recommendations. This module never dispatches agents.

Availability, independence and benefit inputs are caller observations, not
authenticated host capabilities. Keep intensity, risk and topology separate.
"""
from __future__ import annotations

from datetime import datetime, timezone
import re

from .core import require, clean_text
from .routing import choose

TOPOLOGIES = ("direct", "parallel-scouts", "pipeline", "independent-review", "deliberation")


def _object(data, allowed, required=()):
    require(isinstance(data, dict), "Expected JSON object")
    require(not set(data) - set(allowed), "Unknown fields: " + ", ".join(sorted(set(data) - set(allowed))))
    require(set(required) <= set(data), "Missing required fields: " + ", ".join(sorted(set(required) - set(data))))


def _integer(value, label, low=0, high=10000):
    require(type(value) is int and low <= value <= high, f"{label} must be an integer in {low}..{high}")
    return value


def _boolean(value, label):
    require(type(value) is bool, f"{label} must be boolean")
    return value


def _time(value):
    require(isinstance(value, str), "Timestamp must be text")
    try:
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError("Invalid ISO-8601 timestamp") from None
    require(t.tzinfo is not None, "Timestamp must have a timezone")
    return t


def plan(data, *, current_time=None):
    """Return an advisory plan from bounded declared signals without any I/O."""
    _object(data, {"signals", "delegation", "structure", "budget", "benefit_reason", "stop_conditions"}, {"signals"})
    route = choose(data["signals"]).as_dict()
    delegation = data.get("delegation", {})
    _object(delegation, {"availability", "evidence_ref", "observed_at", "expires_at"})
    availability = delegation.get("availability", "unknown")
    require(availability in ("observed", "unavailable", "unknown"), "Invalid delegation availability")
    current_time = current_time or datetime.now(timezone.utc)
    require(current_time.tzinfo is not None, "Current time must have a timezone")
    available = availability == "observed"
    reasons = []
    if available:
        clean_text(delegation, "evidence_ref", 1000)
        observed = _time(delegation.get("observed_at"))
        expiry = _time(delegation.get("expires_at"))
        require(expiry > observed, "Capability expiry must follow observation")
        if observed > current_time or expiry <= current_time:
            available = False
            reasons.append("Delegation observation is future-dated or expired; recheck actual host")
    else:
        for key in ("observed_at", "expires_at"):
            if key in delegation:
                _time(delegation[key])
    structure = data.get("structure", {})
    _object(structure, {"independent_subtasks", "shared_write_sets", "sequential", "contested_decision", "needs_review"})
    independent = _integer(structure.get("independent_subtasks", 0), "independent_subtasks", high=1000)
    shared = _boolean(structure.get("shared_write_sets", False), "shared_write_sets")
    sequential = _boolean(structure.get("sequential", False), "sequential")
    contested = _boolean(structure.get("contested_decision", False), "contested_decision")
    review = _boolean(structure.get("needs_review", False), "needs_review")
    budget = data.get("budget", {})
    _object(budget, {"max_workers", "max_rounds", "max_seconds", "max_tokens"})
    workers = _integer(budget.get("max_workers", 0), "max_workers", high=16)
    rounds = _integer(budget.get("max_rounds", 1), "max_rounds", low=1, high=10)
    for key in ("max_seconds", "max_tokens"):
        if key in budget:
            _integer(budget[key], key, low=1, high=10000000)
    benefit = data.get("benefit_reason", "")
    require(isinstance(benefit, str) and len(benefit) <= 4000, "benefit_reason must be bounded text")
    stops = data.get("stop_conditions", [])
    require(isinstance(stops, list) and len(stops) <= 20 and all(isinstance(v, str) and 0 < len(v.strip()) <= 1000 for v in stops), "stop_conditions must be a bounded text list")
    topology, active, total = "direct", 0, 0
    eligible = available and workers > 0 and bool(benefit.strip()) and bool(stops)
    if not eligible:
        reasons.append("Use direct work until useful delegation, a current capability observation, a worker budget and stop conditions are established")
    elif shared:
        if review:
            topology, active, total = "independent-review", 1, 1
            reasons.append("Overlapping writes require one writer; review a stable version read-only")
        else:
            reasons.append("Shared write sets require direct ownership or explicit host conflict isolation")
    elif sequential:
        topology, active, total = "pipeline", 1, min(workers, 3)
        reasons.append("Dependent phases run sequentially; a stage receipt gates the next stage")
    elif contested and workers >= 2:
        topology, active, total = "deliberation", 2, 2
        reasons.append("Two independent positions followed by one bounded evidence-based synthesis; no majority-vote acceptance")
    elif independent >= 2 and data["signals"].get("risk", "unknown") not in ("unknown", "critical"):
        topology = "parallel-scouts"
        active = total = min(workers, independent, 3)
        reasons.append("Start with at most three independent workers; expand only after observing a bottleneck")
    elif review:
        topology, active, total = "independent-review", 1, 1
        reasons.append("Use a separate read-only reviewer of the submitted revision")
    else:
        reasons.append("No independently divisible or material review need established")
    return {"ok": True, "route": route, "topology": topology,
            "max_active_workers": active, "suggested_assignments": total,
            "max_rounds": min(rounds, 2) if topology == "deliberation" else rounds,
            "budget": budget, "stop_conditions": stops, "reasons": reasons,
            "execution_performed": False, "dispatch_receipts": [],
            "host_capability_verified": False, "authorization_granted": False,
            "note": "Caller observations support advice only. Confirm native capabilities and existing scope at dispatch. A plan is not an agent, authorization or receipt."}


def validate_delegation(data):
    """Validate a bounded delegation contract; never authenticate or dispatch it."""
    required = {"task_id", "purpose", "baseline", "read_scope", "write_scope", "dependencies", "acceptance", "forbidden_actions", "budget", "stop_conditions", "return_format"}
    _object(data, required | {"receipt_ref"}, required)
    require(isinstance(data["task_id"], str) and re.fullmatch(r"[A-Za-z0-9._-]{1,100}", data["task_id"]), "Invalid task_id")
    for key in ("purpose", "baseline", "return_format"):
        clean_text(data, key, 4000)
    for key in ("read_scope", "write_scope", "dependencies", "acceptance", "forbidden_actions", "stop_conditions"):
        values = data[key]
        require(isinstance(values, list) and len(values) <= 100 and all(isinstance(v, str) and 0 < len(v.strip()) <= 1000 for v in values), f"Invalid {key}")
        if key in ("acceptance", "stop_conditions"):
            require(values, f"{key} cannot be empty")
    budget = data["budget"]
    _object(budget, {"max_attempts", "max_seconds", "max_tokens"}, {"max_attempts", "max_seconds"})
    _integer(budget["max_attempts"], "max_attempts", low=1, high=20)
    _integer(budget["max_seconds"], "max_seconds", low=1, high=86400)
    if "max_tokens" in budget:
        _integer(budget["max_tokens"], "max_tokens", low=1, high=10000000)
    if "receipt_ref" in data:
        clean_text(data, "receipt_ref", 1000)
    return {"ok": True, "task_id": data["task_id"], "contract_valid": True,
            "dispatch_performed": False, "receipt_authenticated": False,
            "note": "Structural validation only. Resource paths and receipt references are untrusted text; the host must enforce actual read/write scope and dispatch."}
