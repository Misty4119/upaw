# Getting started

UPAW is a workflow framework that helps an AI agent choose a proportionate
approach, carry out authorized work, verify outcomes, and preserve safe
continuity. A skill provides instructions; it does not create tools, permissions,
background tasks, or a security sandbox.

## First interaction

Install the primary skill using [Installation](INSTALLATION.md), then give the
host a concrete task. For example:

> Compare the two migration options, inspect the affected files, recommend one
> with evidence, and do not edit files yet.

For a direct request, UPAW is designed to keep the work direct. For substantial
work, it helps define the outcome, unknowns, safe actions, acceptance checks,
and a concise handoff if work needs to continue later.

## Explore the workflow router

In a source checkout with Python 3.11+:

```sh
python scripts/upaw.py profiles
python scripts/upaw.py route-text "Review this API change for correctness and security"
```

The router is advisory. Its output is a recommendation, not authorization or
an automatic tool invocation.

## Try a managed project install

Preview the generic project resources before applying them:

```sh
python scripts/upaw.py install --target ./my-project --profile generic
python scripts/upaw.py install --target ./my-project --profile generic --apply
```

Review the preview and target directory before adding `--apply`. Replacing a
managed copy requires an explicit `--replace`; removal is quarantined rather
than silently deleted. See [the CLI guide](27-v42-cli.md) for exact behavior.

## Continue across sessions

For work that genuinely needs continuation, record the goal, current state,
decisions, evidence, unresolved effects, and one next action in a project-owned
handoff. Recheck live files and external state before resuming. Do not store
credentials or unrelated personal history in a checkpoint.

## Optional local records

The runtime provides explicit SQLite-backed workflow records and inspection
commands. These remain local and opt-in; UPAW does not upload them. Back up a
database before migration and see [durable execution](03-durable-execution.md)
and [security boundaries](05-security-authority.md).
