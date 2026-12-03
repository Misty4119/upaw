"""Deterministic, explanatory, read-only adaptive workflow router.

All signals are hints. No signal grants host capabilities or authenticates an actor.
"""
from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any

TIERS = ("direct", "lite", "standard", "deep", "program")
PATTERNS = ("answer", "patch", "build", "debug", "explore", "research", "experiment",
            "audit", "migrate", "incident", "monitor", "recover", "creative", "data")
DOMAINS = ("general", "engineering", "research", "science", "media", "writing", "business", "data", "operations")
RISKS = ("low", "standard", "high", "critical", "unknown")
ROUTER_MODES = ("auto", "suggest_only", "pinned", "manual", "dry_run")


class RouteError(ValueError):
    pass


def _check_int(value: Any, name: str, maximum: int):
    if type(value) is not int or not 0 <= value <= maximum:
        raise RouteError(f"{name} must be an integer between 0 and {maximum}")
    return value


@dataclass(frozen=True)
class RoutePlan:
    proposed_tier: str
    effective_tier: str
    risk_guard: str
    execution: str
    durability: str
    concurrency: str
    score: int
    pattern: str
    domain: str
    router_mode: str
    reasons: tuple[str, ...]
    authorization_required: bool
    host_authorized: bool
    def as_dict(self):
        return {"ok": True, **asdict(self), "reasons": list(self.reasons),
                "note": "Classification is NOT authenticated permission, external execution, or proof of completion."}


def choose(data: dict, previous: str | None = None, safe_boundary: bool = False,
           stable_checkpoints: int = 0) -> RoutePlan:
    if not isinstance(data, dict):
        raise RouteError("Task routing input must be an object")
    known = {"pattern", "domain", "risk", "router_mode", "requested_tier", "steps",
             "dependencies", "external_systems", "uncertainty", "independent_subtasks",
             "verification_demand", "spans_sessions", "external_side_effect",
             "scope_authorized", "persistent_write_authorized"}
    extra = set(data) - known
    if extra:
        raise RouteError("Unknown route signals: " + ", ".join(sorted(extra)))
    pattern = data.get("pattern", "answer")
    domain = data.get("domain", "general")
    risk = data.get("risk", "unknown")
    mode = data.get("router_mode", "auto")
    for key, value, choices in (("pattern", pattern, PATTERNS), ("domain", domain, DOMAINS),
                                ("risk", risk, RISKS), ("router_mode", mode, ROUTER_MODES)):
        if value not in choices:
            raise RouteError(f"{key} must be one of {', '.join(choices)}")
    steps = _check_int(data.get("steps", 1), "steps", 100000)
    if steps < 1:
        raise RouteError("steps must be >= 1")
    dependencies = _check_int(data.get("dependencies", 0), "dependencies", 100000)
    systems = _check_int(data.get("external_systems", 0), "external_systems", 100000)
    uncertainty = _check_int(data.get("uncertainty", 0), "uncertainty", 3)
    independent = _check_int(data.get("independent_subtasks", 0), "independent_subtasks", 100000)
    verify = _check_int(data.get("verification_demand", 0), "verification_demand", 2)
    _check_int(stable_checkpoints, "stable_checkpoints", 100000)
    for key in ("spans_sessions", "external_side_effect", "scope_authorized", "persistent_write_authorized"):
        if type(data.get(key, False)) is not bool:
            raise RouteError(f"{key} must be boolean")
    spans = data.get("spans_sessions", False)
    side_effect = data.get("external_side_effect", False)
    # This is input METADATA, not verification. It cannot confer execution permissions.
    declared_authorized = data.get("scope_authorized", False)
    checkpoint_write = data.get("persistent_write_authorized", False)
    requested = data.get("requested_tier")
    if requested is not None and requested not in TIERS:
        raise RouteError("requested_tier invalid")
    if mode in ("manual", "pinned") and requested is None:
        raise RouteError(f"{mode} mode requires requested_tier")
    score = (0 if steps <= 1 else 1 if steps <= 3 else 2 if steps <= 8 else 3)
    score += min(dependencies, 2) + (2 if spans else 0) + min(systems, 2) + uncertainty
    score += (0 if independent <= 1 else 1 if independent <= 3 else 2) + verify
    proposed = ("direct" if score <= 2 else "lite" if score <= 5 else
                "standard" if score <= 8 else "deep" if score <= 12 else "program")
    floor = "lite" if risk in ("high", "critical") or side_effect else "direct"
    effective = TIERS[max(TIERS.index(proposed), TIERS.index(floor))]
    reasons = [f"complexity score {score} -> {proposed}"]
    if effective != proposed:
        reasons.append("minimum audit tier for high risk or external side effect")
    if requested is not None and mode in ("pinned", "manual"):
        effective = TIERS[max(TIERS.index(floor), TIERS.index(requested))]
        reasons.append("explicit tier preference applied subject to policy floor")
    elif requested is not None and mode == "auto":
        # User can ask to increase control, but a suggestion never silently weakens auto.
        if TIERS.index(requested) > TIERS.index(effective):
            effective = requested
            reasons.append("user requested higher workflow tier")
    if previous is not None:
        if previous not in TIERS:
            raise RouteError("previous tier invalid")
        if TIERS.index(effective) < TIERS.index(previous):
            if not safe_boundary or stable_checkpoints < 2:
                effective = previous
                reasons.append("downgrade deferred until stable safe checkpoints")
            else:
                reasons.append("downgrade allowed at verified safe boundary")
    if risk == "unknown":
        guard = "read-only-until-classified" if not side_effect else "host-approval-required"
    elif risk in ("high", "critical"):
        guard = "host-approval-required" if side_effect else "strong-evidence"
    else:
        guard = "scope-check" if side_effect else "standard-evidence"
    authorization_required = side_effect
    # scope_authorized is a declaration: never unlock tool execution via this router.
    execution = "recommendation-only"
    if side_effect:
        execution = "blocked-needs-host-enforced-permission"
        reasons.append("actual tool effects require host-verified principal/action/resource policy")
        if declared_authorized:
            reasons.append("input scope_authorized is untrusted metadata, not a capability token")
    durability = ("persistent" if checkpoint_write else "proposed-needs-workspace-permission") if spans or side_effect else "ephemeral"
    concurrent = (effective in ("deep", "program") and independent >= 2 and dependencies <= 1
                  and risk not in ("critical", "unknown"))
    concurrency = "eligible-isolated-parallel" if concurrent else "single-agent-default"
    if concurrent:
        reasons.append("parallelism requires independent work boundaries and verified positive benefit")
    return RoutePlan(proposed, effective, guard, execution, durability, concurrency, score,
                     pattern, domain, mode, tuple(reasons), authorization_required, False)
