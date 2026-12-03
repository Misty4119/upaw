> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Evidence, quality gates and human acceptance

## Distinguish identity from truth
A hash shows whether bytes changed. A method string shows what was declared. An outcome field records someone's report. The local built-in validator independently evaluates one narrow predicate against a current local artifact. None of those alone prove comprehensive real-world correctness, validity of a scientific method, security of the executing environment, or existence of a remote artifact.

## Acceptance modes
- **objective:** requires the latest evidence for the criterion to say PASS, have origin `local-file`, link a current intact local artifact, and pass the criterion's predetermined deterministic validation rule.
- **human:** requires the latest recorded human decision for that criterion to be `accept` and the actor differ from the work owner.
- **hybrid:** requires both.

Invalid latest evidence cannot be excused by an older PASS. Changing an artifact invalidates its registered snapshot. A declared PASS that does not originate from verified local-file evidence cannot satisfy an objective criterion. The human acceptance path does not authenticate the actor; treat it as a local assertion.

## Independent review
For risk `low` need 0 unique declared reviewers; `standard` need 1; `high` and `critical` need 2. The latest review from each reviewer is authoritative and is bound to a snapshot of the work contract, registered artifacts, evidence and decisions; material changes require re-review. Any latest `reject` blocks a gate; a follow-up review after remediation must explicitly say what was checked. A reviewer with the same string as owner is not independent. Distinct strings are not proof of true identity separation.

## Gate additional blockers
Work must be in `review`; dependencies complete; no unresolved, failed or uncertain external actions; journal chain intact; every acceptance criterion satisfied; minimum independent reviews met. `finish` executes gate before completing work. `goal-close` only aggregates completed work and openly does NOT independently prove every high-level goal outcome.

## Evidence report template
For each criterion provide description; planned validation; current artifact ID/hash; actual observed check; outcome; provenance caveats; coverage gaps; human decision (when required); and unresolved findings. List test commands and exit codes only if actually executed.

## Regression and amendments
Immutable work criteria avoid silent rewriting. If a legitimate requirement changes, create a new bounded goal or work contract with a clear provenance link and archive/stop the superseded one through an authorized process; formal contract amendment and supersession workflow are not automated here.
