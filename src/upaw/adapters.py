"""Host integration contracts (interfaces only; NEVER silently execute tools).

The UPAW package provides no authenticated HostPolicy implementation and no
trusted remote receipt verifier. Platform integrators MUST implement them.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class Operation:
    """Exact scoped operation; arguments_digest should cover canonical parameters."""
    principal_ref: str
    action: str
    resource: str
    arguments_digest: str
    task_ref: str
    risk: str

@dataclass(frozen=True)
class AuthorityDecision:
    allowed: bool
    policy_version: str
    authenticated_principal_ref: str
    scope_digest: str
    expires_at: str | None
    reason: str

@dataclass(frozen=True)
class EffectReceipt:
    provider: str
    provider_operation_id: str
    operation_digest: str
    observed_state: str
    observed_at: str
    proof_ref: str
    verification_method: str

class HostPolicy(Protocol):
    def evaluate(self, operation: Operation) -> AuthorityDecision: ...

class TrustedEffectVerifier(Protocol):
    def verify(self, operation: Operation, receipt: EffectReceipt) -> bool: ...

class ToolExecutor(Protocol):
    def dispatch(self, operation: Operation, idempotency_key: str,
                 authority: AuthorityDecision) -> EffectReceipt: ...

class HostUnavailable(RuntimeError):
    pass


def require_host_policy(policy: HostPolicy | None, operation: Operation) -> AuthorityDecision:
    """Fail closed. No default allow and no string-based approval bypass."""
    if policy is None:
        raise HostUnavailable("Authenticated host policy adapter not configured")
    result = policy.evaluate(operation)
    if not isinstance(result, AuthorityDecision) or result.allowed is not True:
        raise HostUnavailable("Host policy denied or returned untrusted decision")
    if result.authenticated_principal_ref != operation.principal_ref:
        raise HostUnavailable("Host identity mismatch")
    if not result.scope_digest or not result.policy_version:
        raise HostUnavailable("Host decision lacks scope/policy binding")
    return result
