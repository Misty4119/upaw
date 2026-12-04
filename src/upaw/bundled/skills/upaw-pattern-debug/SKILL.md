---
name: upaw-pattern-debug
description: Diagnose a concrete failure, test competing explanations and verify a minimal corrective change.
license: Apache-2.0
metadata:
  version: "4.2.3"
---

# S2 — Debug pattern

Reproduce the failure or identify precisely why it cannot be reproduced. Inspect live state, inputs, versions and recent changes. Separate observations from hypotheses; choose a test that distinguishes likely causes.

Modify a bounded scope, then verify the original failing path and a relevant regression case. Do not weaken the test to make the fix pass. When repeated attempts yield no information, change the hypothesis or method instead of repeating blindly.

Preserve useful evidence and report remaining uncertainty. Reconcile ambiguous external effects before replay. See [strategy](references/02-strategy-and-research.md) and [recovery](references/05-recovery-and-continuity.md).
