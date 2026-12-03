# Adaptive recovery and continuity

## Inspect before retrying

Classify the blocker: missing intent or authority; absent capability; resource limit; faulty assumption or implementation; integration/ownership conflict; uncertain dispatch; or external failure. Preserve valuable partial work and inspect the real target before resetting anything.

Distinguish confirmed not executed, confirmed success, confirmed failure without effect, partial execution and unknown outcome. A network timeout after dispatch does not establish failure. Reconcile the original request, provider state, logs or a trusted operator's observation before retrying a mutation. Follow the native idempotency protocol; a newly generated key can create a duplicate effect.

When a local approach repeatedly fails without new information, change the hypothesis, fixture, method, decomposition or suitable authorized resource. Keep a bounded attempt budget relative to cost and risk. A retry should identify what changed and what it can teach; no fixed number of retries permits unsafe behavior.

If authority or evidence remains insufficient, stop the affected action and continue only safe independent work. Explain the precise blocker and the smallest decision needed. Use supported cancellation and confirm termination where possible; a termination request does not itself prove that work or side effects stopped.

## Keep distinct state stores

| State | Contents | Authority |
|---|---|---|
| Mission | Intent, scope, budgets, stop conditions | User/host-approved task contract |
| Task execution | Owners, artifact revisions, receipts, pending effects | Live artifacts and native records |
| Domain knowledge | Facts and decisions with sources and freshness | Evidence within its stated scope |
| Improvement history | Attempts to improve workflow/evaluation | Untrusted optimizer data pending review |

Choose one authoritative record for each fact. A checkpoint points to current state; it should not create a competing source of truth. Keep raw artifacts and relevant logs retrievable where allowed. Persist concise facts, decisions, unresolved effects and next steps, not private reasoning transcripts or secrets.

## Resume protocol

1. Confirm the mission remains active within its recorded scope and is not canceled, expired or completed. Existing applicable authorization carries forward; a checkpoint itself grants none.
2. Load the latest concise [RESUME](../assets/RESUME.md) contract and relevant authoritative records.
3. Check exact artifact identities, current workers, changed dependencies, pending reviews and unresolved side effects.
4. Resolve disagreement between notes and observed state before action. Reuse settled results and avoid duplicate dispatch.
5. Select the next useful bounded action and preserve an updated checkpoint after material changes.

If the host cannot retain files, provide a portable handoff. If it can retain files but cannot run between turns, do not promise ongoing execution. A scheduler, persistent worker or event hook must actually exist and be authorized. One completed task does not become a recurring obligation automatically.

## Stop and close a cycle

A cycle may end with a checked deliverable, a falsified hypothesis, a narrowed question or a documented blocker. Record result, evidence, limitations and next action. Continue an ongoing mission only within its remaining authority and budget. Stop for completion, revocation, unsafe conditions, exhausted resources or absence of useful authorized work.

The bundled local runtime provides bounded jobs and state reconciliation. It is not a continuously running server, distributed exactly-once system or source of authenticated external effects.
