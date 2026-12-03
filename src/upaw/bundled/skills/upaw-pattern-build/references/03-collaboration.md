# Real collaboration and accountable integration

Use a team when tasks are independently divisible, useful context isolation is possible, or separate verification materially improves assurance. Work directly when the task is small, tightly sequential or dominated by shared mutable state.

## Select a suitable shape

| Shape | Appropriate use | Main coordination risk |
|---|---|---|
| Direct | Short task or coupled reasoning | Author anchoring |
| Parallel scouts | Independent questions, source families or hypotheses | Duplicate work and contradictory assumptions |
| Pipeline | Dependent research, build, check and integration | Lost context at handoffs |
| Separate reviewer | Material claims or consequential changes | Reviewer echoes author instead of checking |
| Bounded deliberation | Real competing choices | Unproductive debate or vote-based conclusions |
| Persistent role | Authorized recurring responsibility | Unclear lifecycle, budget or revocation |

Use the smallest useful team and adapt to actual host limits. Do not impose a worker count or spawn recursively by default. More agents may increase latency, cost and correlated errors. Reuse a suitable existing worker when appropriate; use fresh context when independence or contamination warrants it.

## Assign and dispatch

Before dispatch, inspect current assignments and existing results. Use [DELEGATION](../assets/DELEGATION.md) for material assignments. Include objective, exact baseline, allowed reads/writes, dependency inputs, resource and attempt bounds, success checks, forbidden actions, output identity and return format. Give native tool instructions and task-local context; omit unrelated private history and secrets.

Resolve the actual host target and use native dispatch. Record the logical task ID, native receipt and accountable owner. A local plan, generated persona or status field is not a worker. Distinguish accepted dispatch, active execution, submitted output and accepted result.

Keep one writer for overlapping mutable resources unless the host provides a verified conflict protocol. Use disjoint files, isolated branches or explicit sequencing. One integrator owns composed behavior and interface checks. An isolated working tree is not an operating-system sandbox.

## Review and disagreement

Give a reviewer the stable artifact, original acceptance criteria and necessary evidence. When independence matters, let the reviewer derive expectations before seeing the author's diagnosis or desired answer. State which checks were independently run and which were only inspected.

A different session or model is not statistical independence. Seek varied sources, fixtures, methods or independent derivation. Do not count paraphrases of one result as multiple confirmations. The legacy local Gate's reviewer-count requirement is metadata bookkeeping; it does not replace methodological quality or authenticated identity.

For a contested decision, collect independent initial positions, identify strongest objections and the evidence that would change each view, then run one targeted test or source check if useful. Bound further rounds by new information and budget. The coordinator decides from requirements and evidence, preserves material dissent and states residual risk. Do not vote on factual truth.

## Track completion and blockers

Workers return task ID, complete/partial/blocked status, exact artifact version, observed checks, limitations and next action. Reconcile reports with artifacts and actual task state before accepting them. Prefer native completion events and waits; poll only when a new decision warrants it.

If a worker is silent, inspect the dispatch and live state before sending a replacement or replaying an assignment. Reconcile uncertain effects first. If native delegation is unavailable, perform sequential analytical passes and identify them as self-review. Do not fabricate agents, meetings, independent reviewers or background progress.
