> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Universal data model: records and contracts

## Definitions
- **Goal:** stable user outcome, title, objective, success_criteria and life-cycle state. It is not equivalent to a collection of completed subtasks unless goal coverage is explicitly designed.
- **WorkItem:** bounded task under one goal, dependency IDs, owner, risk tier and criterion list. Contracts are immutable after creation.
- **Criterion:** ID, description, mode (`objective`, `human`, `hybrid`), and deterministic `validation` rule for objective/hybrid.
- **Artifact:** typed product associated with a work item. Local artifacts store relative path, media type, digest and size at registration. External artifacts store URI and optional declared hash; they are not fetched or authenticated by the CLI.
- **Evidence:** observed outcome, method, summary, criterion, optional artifact, origin (`declared` or `local-file`) and timestamp. A self-declared PASS is non-binding for the objective gate.
- **Review:** author/lens/summary/verdict and timestamp. Latest verdict per distinct reviewer is used. `reviewer` is caller-declared metadata.
- **Decision:** criterion-specific accept or reject by a distinct declared actor, with rationale. Latest decision for each criterion wins.
- **Action:** non-executing record of externally visible action and idempotency key; state can be reserved/in_flight/uncertain/confirmed/failed/compensated.
- **Checkpoint:** summary and ordered next steps, linked to a specific work item.
- **Event:** append-only in SQLite, sequentially linked by SHA-256 hashes. This detects accidental or unauthorized edits that do not rewrite the full chain; a privileged attacker can rewrite the database and recalculate hashes.
- **Candidate:** inert, content-addressed proposal snapshot awaiting separately governed evaluation and installation.

## Invariants
- Every work item belongs to exactly one existing goal.
- Dependencies must exist, belong to the same goal and be complete before a task can be claimed.
- No duplicate criterion IDs within a work item.
- One declared owner per work item; owner is not counted as an independent reviewer or accepting human.
- Registered local artifacts are immutable snapshots in the database; re-registration with another ID does not invalidate past evidence automatically. Existing evidence is rechecked against the stored digest at gate time.
- Work can complete only from `review` and after passing the full gate.
- Original requirements are preserved; changes require a newly created explicitly linked work item or an authorized amendment process outside this release.
- Never embed large media binaries, complete transcripts, private credentials or research datasets in event JSON.

## Stable ID design
IDs must be 1–100 characters from Unicode letters/numbers, `-`, `_`, `.`. Globally unique **within their table**. A work item's criterion ID only needs to be unique within that work item. Each external action idempotency key is unique within a workspace.

## Evidence compatibility
Machine validation rules in this release:
- `sha256_equals`: artifact SHA-256 equals an expected literal digest.
- `size_range`: byte size inside inclusive min/max.
- `text_contains`: UTF-8 file under 2 MiB contains specified text.
- `json_pointer_equals`: UTF-8 JSON under 2 MiB contains an exactly typed value at a JSON Pointer.

Machine checks establish their narrow predicate only; a scientific measurement or audiovisual quality claim cannot be proven by file size alone. Use human/hybrid criteria or host-integrated independent validators for stronger conclusions.

## Schema and migration
`.upaw` database carries `schema_version=1`; application version is 3.0.0. Unsupported schema versions fail without automatic transformation. Back up the workspace before applying any future migrator. `assets/*.schema.json` describes input contracts; runtime validates critical invariants even when an external JSON Schema validator is unavailable.
