---
name: upaw-pattern-recover
description: Resume a disrupted task by validating the checkpoint, reconciling actual state and selecting a safe next action.
license: Apache-2.0
metadata:
  version: "4.2.3"
---

# S2 — Recover pattern

Read the concise handoff and original contract, then inspect authoritative artifacts, task ownership and pending effects. Resolve mismatches before proceeding.

Preserve completed results. Do not replay stale instructions, start a duplicate worker or recreate an external request merely because a report is missing. Confirm whether outcomes succeeded, failed without effect, partially happened or remain unknown.

Continue the next bounded action within current authority and resource limits. Stop at terminal or revoked states. See [recovery and continuity](references/05-recovery-and-continuity.md) and [RESUME](assets/RESUME.md).
