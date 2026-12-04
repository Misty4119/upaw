---
name: upaw-engineering
description: Design, implement, integrate and verify bounded software changes with exact baselines, meaningful tests and honest deployment boundaries.
license: Apache-2.0
metadata:
  version: "4.2.3"
---

# S3 — Software engineering

Inspect the actual baseline, relevant requirements, interfaces and unknown user changes. Define a bounded write set and preserve unrelated work. Use version control or explicit snapshots where useful. Isolated branches reduce conflicts but are not security sandboxes.

Choose a small reversible implementation that meets the goal. Delegate independent components only with interface contracts and an integration owner. Use exact revisions for review. Keep code changes, build output, tests, review and deployed behavior as distinct evidence.

Test the user-visible requirement and plausible failure paths. Verify schema, input, resource and authorization boundaries when affected. Avoid implementation-mirroring tests or unnecessary full-suite repetition; broaden checks to resolve a concrete risk or required gate. A mocked success does not prove live integration.

For a release, verify installation assumptions, dependency versions, package contents and reproducibility appropriate to the task. Passing local tests does not grant merge or deployment authority. Verify actual delivery or external state through authorized host tools when requested.

Use [collaboration](references/03-collaboration.md), [evidence](references/04-evidence-and-evaluation.md) and [recovery](references/05-recovery-and-continuity.md) as needed.
