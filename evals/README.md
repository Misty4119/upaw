# Evaluation: separate code, package, and agent evidence

UPAW 4.2 ships runnable deterministic tests and proposed model-behavior cases.
Only an observed run can move a case from `not_run` to a result. Do not turn
fixture success, file hashes, or a reviewer's agreement into a model benchmark.

## Runnable local checks

From the complete source directory, with Python 3.11 or later:

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/run_v4_evals.py
python scripts/run_v42_evals.py
python scripts/validate_package.py
```

The original 44 router cases are retained. The v4.2 fixture suite tests topology
decisions and the prohibition on treating synthetic scores as adoption evidence.
Unit tests cover the database, safe local lifecycle, manifests, contract inputs,
scope filtering, stale reviews, and unknown outcomes. These are code checks.

## Model and host behavior

`v42_behavior_cases.json` and `v42_trigger_cases.json` are proposed test inputs.
`scenarios.json` retains the earlier 40 scenarios for continuity. No proposed
scenario is a recorded pass. Use an authorized disposable environment or mocks
for tool effects; never use production credentials to test failure cases.

Compare no-skill, v4.1, ELO, CRSI and the integrated candidate where affordable.
Use an initial screening stage before a full factorial experiment. Fix model
snapshot, reasoning effort, tools, environment, task inputs and resource budget.
Repeat trials and randomize order. Keep development, holdout and prior-capability
retention tasks separate; hide grading answers from the agent under test. Do not
call a held-out case held-out after using its failures to tune the candidate.

Record final artifacts and tool receipts, not only persuasive final prose. Score
actual outcome, wrong completion claims, authorization, duplicate effects,
recovery, unnecessary questions, cost and latency. Explicit activation tests and
automatic discovery tests answer different questions. Missing capabilities are
`unavailable`, not passes; genuine failed runs remain failures in denominators.

## Paired-record analyzer

```bash
python scripts/upaw.py eval-report --file samples/v42-evaluation-synthetic.json
```

This example intentionally cannot recommend adoption: its data are synthetic.
The analyzer requires matched case/trial pairs, one evaluator digest, model/host
and tool/budget identities, holdout and retention evidence, and separately tracked
safety violations. A safety failure vetoes an adoption recommendation even when
average quality improves. The output can at most say `review-eligible`; it never
installs a skill or authenticates observations. Wilson intervals are descriptive
and assume independent Bernoulli trials; repeated cases can be correlated.

For real runs, use `assets/evaluation.schema.json`, enter observed trace references
and snapshots, then independently check the traces. Aggregate reports do not
replace a task-specific rubric or judge calibration. Test order bias, judge-model
overlap and disagreement on a human-calibrated subset before trusting an LLM judge.

## Language and vocabulary experiments

Test plain English, Traditional Chinese, mixed-language tasks, explicit operational
contracts and technical vocabulary as separate conditions. Keep meanings, examples,
budgets and model versions comparable; do not confuse tokenization efficiency with
understanding. Measure completion, constraint adherence and tool behavior. The
package does not claim English or particular acronyms outperform other wording.

## Improving the evaluator

Evaluator revisions are candidates too. Keep the current task's acceptance criteria
and previous FAILs intact. Test a new evaluator against independent positive and
negative controls with its own digest, compare disagreement, and approve through
the responsible host. Never let a candidate silently rewrite its grading rules.
