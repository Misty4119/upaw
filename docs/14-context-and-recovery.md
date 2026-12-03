> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# Checkpoint v2 / Resume Contract

A checkpoint is a **versioned continuity record**, not a permission token or evidence of tool completion. It should capture: task ID, scoped objective, what actually completed, source references, artifact digests, decisions/constraints, time and provenance, missing or stale information, uncertain external actions, blockers, and safe next steps.

`task-checkpoint --file samples/task-checkpoint.json` stores an explicit compact checkpoint for a persisted TaskEnvelope. `task-resume TASK-001` compares the checkpoint's stored contract to the current task and blocks if it changed, if side effects remain uncertain, or if no checkpoint exists. No tool execution is invoked by `task-resume`.

For WorkItem workflows use `checkpoint` and `resume`. They check changed local artifacts and uncertain `in_flight` actions. Resume must re-evaluate file existence, current policy and real provider status, rather than trusting old filenames or human assertions as current.

Task checkpoint JSON can include `uncertain_actions` to explicitly block recovery. `source_ledger`, `evidence_ledger`, `observed_at`, and `expires_at` remain user-supplied metadata; there is no built-in semantic memory engine or automatic source refresh in v4.0.0. Never store secrets as checkpoint text.
