> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Domain profiles: contracts and evidence

## General rule
A profile may add domain-specific artifact classes, validators, instructions and professional review roles. It must not redefine the universal goal/work/authority/event model or bypass S0.

## Software engineering
Artifacts: specifications, source change sets, test results, build outputs, release references. Typical risks: data loss, privilege escalation, insecure deployment. Verification: scoped test cases, reproducible environment, negative tests, independent review, integration checks where appropriate. Version control optional.

## Media production
Artifacts: brief, script, storyboard, source footage, edit timeline, render jobs, caption files and delivery media. Technical requirements can be checked with external media validators, but aesthetic, legal/consent and editorial acceptance generally require humans. Render jobs may have financial cost; record side effects and reconcile before retry.

## Scientific research
Artifacts: research plan, protocol, dataset, experiment log, seeds, analysis, charts, preprints and conclusion. Never treat an experiment file existing as proof a hypothesis is true. Track null results, uncertainty, data lineage, replication limitations and authorization for physical procedures.

## Deep research and exploration
Artifacts: search log, bibliography, extracted sources, dated claim map, contradictions, research memo and open questions. Validate exact citations, distinguish event dates from publication dates and perform explicit evidence refresh. Stop when budget or defined scope is exhausted rather than claiming final truth.

## Subjective versus objective acceptance
A single work item can combine multiple criteria: `objective` for deterministic format checks, `human` for creative/editorial review, and `hybrid` for both. External tools can supply further evidence, but this release does not authenticate it; a host must implement that bridge and govern its authority before treating it as verified.

## Worked examples
See `profiles/engineering.md`, `profiles/media.md`, `profiles/science.md`, `profiles/research.md`, and the structured JSON samples in `samples/`.
