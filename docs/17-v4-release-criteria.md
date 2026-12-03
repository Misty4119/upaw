> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# v4.0.0 Baseline Release Tests (historical)

## Required local checks
- 51 original tests (adapted once where v4 correctly invalidates a stale review) + v4 invariants and Router tests.
- Packaging manifest matches every bundled file, SHA-256 and byte size; catalog references valid skill Markdown.
- `route` works without `.upaw`; `doctor` doesn't initialize directories; read-only SQLite commands cannot mutate state.
- Closed Goal cannot accept new Work. Human acceptance invalidates after new/changed material. Risk level includes any Action. High-risk self-declared confirmation blocked.
- Task state checks, router override floors, unknown-risk stop for external effects, checkpoint invalidation, downgrade hysteresis.
- v3 schema 1 migration tested with backup and schema 2 reopen; inspect old human approvals manually after migration.

## Historical v4.0.0 non-claims (some capabilities added in v4.1.0)
No authenticated actor/host policies; no remote effect verification; no actual runner or scheduler; no live MCP/A2A adapter; no automatic checkpoint timing; no vector/long-term semantic memory; no enterprise permission enforcement; no tamper-proof external event anchor; no verified exactly-once external actions. Tests do not establish security suitability for production use. Independent integration evaluation remains required before high-risk deployment.

## Future evaluation gates
Build representative small/medium/large cases and *small high-risk* counterexamples; measure wrong-tier selection, token/latency overhead, false completion, external effects, recovery correctness and human review burden. Do not use aggregate success rate to excuse critical policy bypass.
