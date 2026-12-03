> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# CLI operation reference

Use from package root: `python scripts/upaw.py [--workspace /existing/path] COMMAND ...`. The global `--workspace` argument must come before `COMMAND`.

| Command | Arguments | Effect |
|---|---|---|
| `version` | none | Package and schema |
| `doctor` | none | Read-only initialization / health report |
| `init` | none | Creates `.upaw/` and database (write permission needed) |
| `status`, `audit-verify` | none | Counts / checks linked events |
| `goal-create` | `--file JSON` | Creates goal contract |
| `goal-close` | `goal_id` | Closes goal if every work item completed |
| `work-create` | `--file JSON` | Creates immutable work item |
| `work-claim` | `work_id --owner label` | Atomically claims dependency-ready work |
| `work-transition` | `work_id --state STATE` | Controlled state transition |
| `work-show`, `work-list` | `work_id` / `goal_id` | Read-only detail or list |
| `artifact-add` | `--file JSON` | Registers local content digest or external URI |
| `evidence-add` | `--file JSON` | Records criterion-specific evidence |
| `review-add` | `--file JSON` | Records reviewer metadata and verdict |
| `decision-add` | `--file JSON` | Records human criterion acceptance metadata |
| `gate` | `work_id` | Returns checked coverage and blockers |
| `finish` | `work_id` | Completes only if Gate passes |
| `action-register` | `--file JSON` | Reserves idempotency key, no actual action |
| `action-transition` | `action_id --state STATE --note TEXT` | Records action state; no actual action |
| `checkpoint` | `--file JSON` | Saves durable handoff |
| `resume` | `work_id` | Read-only recovery report |
| `skills-list`, `skills-resolve` | none / `--tags a,b` | Static catalog and dependency resolution |
| `skill-propose`, `skill-inspect` | `--file JSON` / `candidate_id` | Inert candidate snapshot and inspection |

## Demonstration, after explicit workspace authorization
```
python scripts/upaw.py --workspace /some/work init
python scripts/upaw.py --workspace /some/work goal-create --file samples/goal.json
python scripts/upaw.py --workspace /some/work work-create --file samples/work.json
python scripts/upaw.py --workspace /some/work work-claim WORK-001 --owner agent-main
```
Write `/some/work/result.json` containing `{"passed":true}` as an *actual observed test report*, not a fabricated placeholder. Then:
```
python scripts/upaw.py --workspace /some/work artifact-add --file samples/artifact.json
python scripts/upaw.py --workspace /some/work evidence-add --file samples/evidence.json
python scripts/upaw.py --workspace /some/work review-add --file samples/review.json
python scripts/upaw.py --workspace /some/work work-transition WORK-001 --state review
python scripts/upaw.py --workspace /some/work gate WORK-001
python scripts/upaw.py --workspace /some/work finish WORK-001
python scripts/upaw.py --workspace /some/work goal-close GOAL-001
```
The example's check only verifies that the JSON report contains a typed Boolean `true`. It does not authenticate the test runner or prove underlying external tests were actually run.

## Exit codes
0 = command successfully completed / queried gate allowed; 2 = invalid input or blocked gate; 3 = database/IO error or state conflict. JSON is returned to stdout for normal results and stderr for exceptions. A blocked `gate` returns JSON with `ok=false` and exit code 2.

## File safety
`artifact-add` local paths are relative to the chosen workspace and must resolve inside it; `.upaw` internals are excluded. External URIs are recorded but never fetched. `skill-propose` accepts only a local file under the workspace and makes a read-only content-addressed snapshot capped at 2 MiB. All JSON contracts are UTF-8. Do not put credentials in records.

## Recovery hints
A work item without a checkpoint returns a blocker rather than inventing state. Local artifacts may become stale. An external action left `in_flight` is unresolved until explicitly reconciled and its state updated.
