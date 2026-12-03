> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# Adaptive Router Specification (v4.0.0)

## Input and trust
`choose(data)` accepts JSON `pattern`, `domain`, `risk`, `router_mode`, `requested_tier`, `steps`, `dependencies`, `spans_sessions`, `external_systems`, `uncertainty`, `independent_subtasks`, `verification_demand`, `external_side_effect`, `scope_authorized`, `persistent_write_authorized`. Unknown input fields are rejected (fail closed on misspelled flags); default risk `unknown`; numeric scores validated strictly (not bool-as-int). User or model inputs never constitute host permission. `scope_authorized` is retained only as untrusted annotation; `host_authorized` remains false.

Score (heuristic, not empirically calibrated): steps bucket 0..3 + dependencies 0..2 + spanning sessions 0/2 + external systems 0..2 + uncertainty 0..3 + independent parallelism 0..2 + verification 0..2. `0..2=direct`, `3..5=lite`, `6..8=standard`, `9..12=deep`, `>=13=program`.

Risk/scope floor: high/critical or external side effects require at least Lite audit capability; unknown risks default to read-only-until-classified. High risk doesn't imply Program. Scope authorization requires a host-verified policy decision and actual tool permission; router **never dispatches**.

`auto` chooses based on complexity and explicit user requests for more rigor; `suggest_only` creates a recommendation without switching runtime; `pinned` / `manual` express explicit intensity preferences subject to the risk floor; `dry_run` only previews. All are advisory until a host actually implements them.

Upgrade on added scope, action risks, high uncertainty, new dependencies, failure loops, or longer horizon. Downgrade only at a safe boundary after two stable checkpoints. The route replan CLI `--safe-boundary` is a caller assertion and **cannot attest that a host approved the downgrade**. The local replan prevents risk reduction and forgetting recorded side effects.

## Why not train a router now?
Current suite has no labeled production outcomes, and optimizing an LLM scorer on intuition would invite unsafe under-classification. Record route explanations, compare labels, then calibrate thresholds against representative workloads. Never use average accuracy to override a critical safety invariant.

## Bilingual plain-language intake

`route-text --text "幫我修正 README 的錯字"` performs **conservative rule-based keyword recognition** and returns route+intake metadata, always with `needs_review=true` and low confidence. Unknown safety risk remains `unknown`. It does not inspect files, infer verified privileges, use an LLM, or promise accurate classification of every natural-language request. Its keyword categories are intended only as a convenient first-stage proposal. Never use it as final security policy.
