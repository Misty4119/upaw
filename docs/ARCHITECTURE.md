# Architecture

UPAW is an independent workflow framework with one coordinating entry point,
portable instructions, modular operating guidance, and optional deterministic
local utilities. It is more than a flat collection of unrelated skills.

## Product layers

1. **Portable workflow contract:** root `SKILL.md` and `PORTABLE.*.md` explain
   how to orient, decide, act, verify, adapt, and stop or continue.
2. **Composable guidance:** 26 component skills, five effort levels, fourteen
   task patterns, nine domain profiles, references, and schemas provide
   progressively loaded detail.
3. **Optional Python runtime:** standard-library CLI and SQLite-backed local
   records support deterministic routing, validation, backups, and explicit
   workflows. Runtime functionality never implies external authorization.

## Flow

```mermaid
flowchart TD
  A[User goal and host policy] --> B[UPAW entry]
  B --> C[Choose proportionate effort]
  C --> D[Select a task pattern and domain guidance]
  D --> E[Authorized host tools or local runtime]
  E --> F[Verify deliverable and effects]
  F --> G{Complete or continue?}
  G -->|Complete| H[Stop with evidence]
  G -->|Continue| I[Scoped handoff and revalidation]
  I --> B
```

## Authority and persistence

The host supplies the model, authenticated identity, tools, operating-system
isolation, scheduling, and external policy. UPAW does not grant any of these.
SQLite records are local evidence and workflow state, not cryptographic proof or
remote coordination. Adaptation proposals remain inert until an authorized
review and release process adopts them.

See the [v4.2 architecture](26-v42-architecture.md), [data model](02-data-model.md),
[durable execution](03-durable-execution.md), and
[security and authority model](05-security-authority.md) for implementation
details.
