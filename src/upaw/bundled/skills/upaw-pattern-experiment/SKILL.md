---
name: upaw-pattern-experiment
description: Test a falsifiable hypothesis with a fixed comparison, bounded execution and honest treatment of negative or missing outcomes.
license: Apache-2.0
metadata:
  version: "4.2.2"
---

# S2 — Experiment pattern

State the question, baseline, hypothesis, expected observation, control and resource limit before execution. Preserve inputs, environment, seeds and evaluator version where relevant.

Keep development feedback separate from final held-out evaluation. Record failures, missing outcomes and protocol changes. Do not retrofit expected results or discard inconvenient trials. A completed run can reject the hypothesis while satisfying the experiment's purpose.

Interpret the result within its conditions and generalization limits. Decide whether to replicate, refine, pilot or stop. See [evidence and evaluation](references/04-evidence-and-evaluation.md).
