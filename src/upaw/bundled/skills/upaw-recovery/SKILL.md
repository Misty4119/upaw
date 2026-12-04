---
name: upaw-recovery
description: Recover interrupted, failed or multi-session work by reconciling live state and preserving concise, safe next actions.
license: Apache-2.0
metadata:
  version: "4.2.3"
---

# S1 — Recovery and continuity

Inspect actual state before retrying. Classify missing intent/authority, capability, resources, technical failure, coordination conflict or uncertain external outcome. Preserve valuable artifacts and previous evidence. When the same approach yields no new information, change a meaningful variable within a bounded attempt budget.

On resume, verify the mission is still active, inspect relevant artifacts and task records, reconcile workers and pending effects, then continue from settled results. `in_flight`, `uncertain` or a missing remote response require reconciliation before replay. Do not create a new request key or duplicate worker to bypass unknown state.

Keep task execution, domain knowledge and optimizer experience distinct. A checkpoint is a pointer to evidence and current state, not new authority. Preserve goal, scope, exact artifact IDs, observed results, unresolved actions, decisions and one next bounded action. Do not retain private reasoning transcripts or secrets.

Stop at completion, revocation, expiry or exhausted resources. A persistent file is not a scheduler. Without actual host continuation, deliver a handoff rather than promising work between turns. See [recovery and continuity](references/05-recovery-and-continuity.md) and [RESUME](assets/RESUME.md).
