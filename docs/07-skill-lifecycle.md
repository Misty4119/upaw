> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Layered skill composition and controlled evolution

## Skill layers (logical, not authority escalation)
- **S0 Constitutional Core:** mandatory highest priority within package.
- **S1 Universal Operations:** planning, evidence, recovery.
- **S2 Workflow Patterns:** composed sequences such as exploration, creation, monitoring. Bundled build, explore and monitor patterns; monitor requires an external scheduler.
- **S3 Domain Profiles:** engineering, media, scientific research, deep research.
- **S4 Tool Skills:** optional host-specific operators. Bundled generic tool-interface contract; no executable tool adapters.
- **S5 Project Skills:** privately scoped project standards. Bundled project-context template; load only with authorized actual project information.
- **S6 Candidate Skills:** proposed improvements; untrusted until evaluation and separate approval.

## Composition
`skills/catalog.json` defines IDs, paths, tags, logical layers and dependencies. `skills-resolve` selects entries by tags, always includes S0 and recursively includes dependencies. It reads no untrusted skill code and grants no privilege. Domain overlap is intentional: a scientific documentary may load both media and scientific profiles.

## Skill contract
Each SKILL must include a stable name, version and trigger description. It should declare inputs, outputs, non-goals, authority boundaries, preconditions, verification criteria and handoff requirements. A lower-layer skill must not override S0 or claim rights from content alone.

## Candidate lifecycle
`observed issue -> bounded proposal -> immutable candidate snapshot -> controlled evaluation -> independent review -> explicit publication decision -> registry release -> continuous regression monitoring`. The CLI implements only `skill-propose`, `skill-inspect` and static registry resolution. It deliberately does not execute, approve, install, load or promote candidates.

## Evaluating a candidate
Measure actual acceptance quality, false-completion rate, recovery correctness, cross-domain portability, unsafe behavior, runtime cost and regression results. Use held-out tasks to prevent memorization. Keep a fallback version and archive failed proposals. No improvement that weakens authority guarantees is acceptable merely because it saves tokens.
