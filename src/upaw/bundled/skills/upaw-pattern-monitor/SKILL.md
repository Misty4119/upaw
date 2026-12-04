---
name: upaw-pattern-monitor
description: Define an authorized recurring observation with freshness, deduplication and stop conditions on a real host scheduler.
license: Apache-2.0
metadata:
  version: "4.2.2"
---

# S2 — Monitor pattern

Specify condition, source, freshness, cadence, resource ceiling, notification threshold, duplicate-suppression key, quiet period and expiry or owner stop control.

A monitor needs actual host scheduling or event support. This package does not provide a background scheduler. If unavailable, perform the current bounded check and provide a handoff; do not imply future execution.

Confirm a triggered change against the current source. A notification or follow-up action must remain within its own applicable authority. Preserve the last observed state and reconcile uncertain notifications before replay. See [capabilities](references/01-capability-and-authority.md) and [continuity](references/05-recovery-and-continuity.md).
