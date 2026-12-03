> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Memory and context strategy

## Four memory classes
1. **Working:** temporary current-context notes, the active task, immediate constraints and current plan. Can be regenerated; never considered the sole source of truth.
2. **Episodic:** timestamped events, tool observations, decisions, experiments and recoverable checkpoints. Stored as durable records when material.
3. **Semantic:** validated facts, domain knowledge, open hypotheses and their sources. This release has no automatic semantic retrieval store; document sources explicitly in goal/work artifacts.
4. **Procedural:** reusable workflows and skills with versions, dependencies and evaluation evidence. Candidate skills must remain inert until independently approved.

## Memory quality requirements
Every consequential remembered fact should carry its source, observation time, effective time when applicable, scope, known uncertainty, contradictions, privacy status and invalidation rule. Do not merge model inference with verified observation.

## Context load strategy
Load S0 and the current goal; then selected work item, latest checkpoint, unresolved blockers and just the necessary domain skills. Fetch additional artifacts only when needed. Summarize older events but preserve original records. Refuse to claim a summary is an authenticated factual source.

## Compaction checkpoints
A useful checkpoint answers: last known verified status, artifact versions, pending external actions, current hypotheses, missing evidence, outstanding human approvals, next safe actions and explicit stop condition. Never store free-form secrets or full private chat archives by default.

## Limitation
No embedding/vector retrieval, automated deduplication, semantic conflict resolver or long-term memory consolidation loop is supplied by this CLI. Those are optional future adapters, not operational claims.
