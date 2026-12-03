> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Architecture and module boundaries

## Mission
Preserve long-lived work outcomes across agents, models, domains and sessions without depending on a particular editor, model, source repository or storage medium. Domain-specific knowledge is optional; control-plane invariants are portable.

## Eight execution layers
| Layer | Stable concern | Status in 3.0.0 |
|---|---|---|
| L0 Durable Foundation | transactional state, stable IDs, event journal, recovery, no blind replay | Local SQLite implementation |
| L1 Universal Data Model | Goal, WorkItem, Artifact, Evidence, Decision, Review, Event, Action | Implemented local records; some semantic objects remain in documentation |
| L2 Workflow Control | dependency-ready work, transitions, completion gate | Implemented local state machine; no remote scheduler |
| L3 Agent & Tool Execution | agent and tool adapters, delegation, interoperability | Host-supplied; no executor bundled |
| L4 Memory & Context | episodic logs, workspace facts, summarized checkpoints | Event log and checkpoint; no automatic semantic index |
| L5 Quality & Governance | objective validation, reviewer separation, human acceptance | Local deterministic checks and declared actors, not authenticated |
| L6 Skill System | skill metadata, layered selection, candidate lifecycle | Static catalog, dependency resolution, inert proposals |
| L7 Domain Applications | professional workflows and validators | Four instructional profiles and examples |

**Crosscutting:** Authorization, secrets handling, privacy, trace IDs, data retention, auditing, identity. These are not waived by domain skills.

## Portable kernel
All domains share these abstract relationships:
`Goal -> WorkItem -> Artifact -> Evidence -> Decision`. `Run` and `Claim` are conceptual universal model types. The current CLI records work, artifacts, evidence and events and does not expose first-class `Run` or `Claim` tables; add these under a future schema migration rather than inventing them in the UI.

## Boundaries
1. Agent runtime makes plans and uses approved tools; control plane records facts and determines gate readiness.
2. Storage module does not execute external actions.
3. Validator performs only predetermined local checks. It cannot attest tool origins or broader semantic quality.
4. Skill registry returns paths and dependencies; loading a skill is a host decision.
5. Domain packs supply domain-specific guidance, not new default authority.

## Portability
The root skill needs Markdown only. The local engine needs Python 3.11+, SQLite in Python stdlib, and an existing directory. No Git requirement, no network calls, no cloud account. Database state lives in `<workspace>/.upaw/state.sqlite` and candidate snapshots in `.upaw/candidates`. Large artifacts stay in the workspace or external storage.

## Non-goals in this release
Production distributed orchestration, remote locking, hardware sandbox, external identity proof, dedicated video/scientific tools, model hosting, and automatically promoted skills are intentionally absent. Such abilities must be implemented and independently tested before being claimed.
