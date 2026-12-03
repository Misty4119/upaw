> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# v4 CLI Commands and Minimal Workflows

Python 3.11+, no third-party Python dependencies. All output is JSON; nonzero exit code means error or blocked. Prefer `python scripts/upaw.py` from package root, or `pip install .` and `upaw`.

## Zero-workspace dry route (no state writes)
```sh
python scripts/upaw.py version
python scripts/upaw.py route-demo  # legacy demo compatibility; still read-only
python scripts/upaw.py route-text --text "幫我修正 README 的錯字"
python scripts/upaw.py route --file samples/route-small.json
python scripts/upaw.py route --file samples/route-critical.json
python scripts/upaw.py skills-list
```

## Persist only when workspace write is explicitly permitted
```sh
python scripts/upaw.py --workspace /absolute/existing/directory init
python scripts/upaw.py --workspace /absolute/existing/directory task-create --file samples/task-small.json
python scripts/upaw.py --workspace /absolute/existing/directory task-show TASK-001
python scripts/upaw.py --workspace /absolute/existing/directory task-transition TASK-001 --state running
python scripts/upaw.py --workspace /absolute/existing/directory task-checkpoint --file samples/task-checkpoint.json
python scripts/upaw.py --workspace /absolute/existing/directory task-resume TASK-001
python scripts/upaw.py --workspace /absolute/existing/directory task-replan TASK-001 --file samples/route-medium.json
python scripts/upaw.py --workspace /absolute/existing/directory task-transition TASK-001 --state review
python scripts/upaw.py --workspace /absolute/existing/directory task-transition TASK-001 --state completed --evidence-summary 'Local diff checked; not independently attested'
```

`route-text` uses rule-based bilingual cues, marks confidence LOW and never grants permissions. For more precise results, an agent or user may supply structured `route` signals.

`task-transition completed` is unavailable for lightweight task contracts with registered external effects/high-risk guard; upgrade to a host-backed workflow and trusted evidence mechanism. No CLI invocation issues external operations.

`--safe-boundary` for `task-replan` is an unauthenticated caller claim about a downgrade boundary; do not use as authority override. Supported routing modes: auto, suggest_only, manual, pinned, dry_run.

The v3 commands remain available: `goal-create`, `work-create`, `work-claim`, `artifact-add`, `evidence-add`, `decision-add`, `review-add`, `gate`, `finish`, `checkpoint`, `resume`, `action-register`, `action-transition`, `skill-propose`, etc. All require the current schema 2 for state changes.
