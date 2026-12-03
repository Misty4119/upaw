> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# Release acceptance and compatibility

## Version and supported environment
Public package version `3.0.0`; on-disk state schema version `1`. Root Agent Skill works as Markdown; enhanced CLI requires Python 3.11+, SQLite in standard library, an existing workspace and explicit permission to create `.upaw`.

## Release checks
1. `python scripts/validate_package.py` must confirm all skill entries, docs, example JSON, source files, manifest hashes and bounded skill catalog dependencies exist.
2. `PYTHONPATH=src python -m unittest discover -s tests -v` must pass.
3. Blocked gate must return exit code 2; a passing gate must require actual deterministic local validation or recorded human acceptance, plus appropriate reviewer count.
4. Recovery must flag uncertain external actions and changed artifacts. Duplicate action idempotency keys cannot start distinct actions.
5. Untrusted candidate files must never become executable or active just because they were proposed.
6. All read commands must leave an uninitialized workspace untouched.

## Behavioral evaluation
`evals/scenarios.json` holds manually executable, domain-neutral scenarios and expected decisions. It is not a substitute for full tests; a separate test runner is required for automatically scoring agent reasoning or tool security across environments.

## Compatibility rules
No silent rewriting of existing `.upaw` state. Unsupported schema versions abort. Versioned, audited migrations must include rollback/backup steps in later releases. Skill identifiers and dependency resolution must be tested before publishing a breaking release.

## Capability honesty
Implemented now: local contracts, task DAG, SQLite events, local artifact integrity, four validators, declared review/acceptance, risk gates, checkpoints, external action ledger, static skill resolver and immutable proposal snapshot.

Not implemented now: network calls, job scheduler, real Agent-to-Agent messaging, provider-side exactly-once guarantees, authenticated reviewers, external CI attestation, user interface, media codec inspector, experimental laboratory executor, semantic search memory, automatic skill approval, cloud multi-user state and automatic schema migrator.
