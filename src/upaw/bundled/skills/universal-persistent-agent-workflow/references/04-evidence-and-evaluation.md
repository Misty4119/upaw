# Evidence, acceptance and evaluation integrity

## Match assurance to the claim

A small reversible edit may need only inspection. A complex result needs checks that can detect plausible failures; an impactful external action may need provider observations and qualified review. Choose checks by the risk that remains, not by a fixed number of tests. Stop redundant checking once the relevant acceptance and review requirements are satisfied.

| Record | What it establishes |
|---|---|
| Hypothesis | A proposed explanation awaiting evidence |
| Source claim | What an identified source says |
| Inference | A conclusion derived under stated assumptions |
| Observation/test | What happened for specified inputs and conditions |
| Separate review | What another execution examined or reproduced |
| Acceptance/adoption | A decision to use a result within a defined scope |

Keep these categories distinct. Preserve exact artifact identity, baseline, inputs, method, observed output, failure evidence and limits. A checksum establishes bytes, not authenticity or semantic correctness. A passing process exit does not prove the requested outcome. A local PASS declaration is not independent attestation.

If using UPAW Work records, objective criteria require the supported validation rule; human criteria require a recorded accepting decision; hybrid criteria require both. Latest failures and rejecting reviews must be resolved through the documented process. The legacy Gate requires 0/1/2/2 distinct declared reviewers for low/standard/high/critical Work. Names are local metadata, not identity verification, and counts do not prove independent methods. Do not pretend a missing trusted reviewer exists to satisfy a gate.

## Review an exact target

Freeze the deliverable and contract for review. Check intention, observable behavior, boundary cases and evidence provenance. Prefer read-only review and safe fixtures over repeating real paid or irreversible effects. A reviewer should list concrete findings and unchecked scope, not demand arbitrary stylistic changes.

When material changes occur, invalidate affected acceptance, retain old findings and rerun the relevant checks. Reuse unaffected evidence when its scope and identity remain valid. If a criterion must change for legitimate reasons, record the authorized contract change separately; do not silently change the oracle to make a failed run pass.

## Evaluate improvements with a fixed comparison

Before testing a candidate, pin baseline/candidate revisions, task set, tool access, model/configuration, budget, metrics, failure rules and evaluator version. Use matched conditions; randomize order or use paired trials when practical. Keep development examples, selection/validation tasks and a final held-out set separate. Do not reveal held-out answers or grading hints to the candidate through prompts, logs or shared memory.

Measure actual outcomes and traces: correctness, false completion, unnecessary actions, recovery, cost/latency and safety failures. Report per-task outcomes and denominators; an aggregate can hide critical regressions. Track missing results rather than dropping them. Repeated runs of one task are not independent task samples. Label small or single-model trials as limited observations.

Compare new capability with retained older capability, relevant domains and negative-trigger tasks. Evaluate language variants by behavior, not vocabulary recognition alone. Do not assume a frontier model benefits from more prescriptive instructions; test removing obsolete reminders as well as adding new ones.

Keep hard authorization and evidence-integrity failures outside any compensating average. A higher quality score cannot buy permission or erase an unsafe effect. An LLM judge is an additional, fallible measurement; calibrate against independent checks or human judgments when important.

## Keep evaluation changes separate

A candidate may propose a new evaluator or missing test, but must not control the evaluator used to approve itself. Preserve the old benchmark result, independently review the new criterion and version both. Repeated selection against one holdout can overfit it; establish a fresh final holdout before a consequential promotion.
