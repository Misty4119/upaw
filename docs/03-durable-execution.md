> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

> **v4 compatibility note:** This chapter is inherited from v3 architecture. For current v4 routing, state schema 2, migration and stricter acceptance invariants, consult `docs/11-adaptive-v4.md` through `docs/18-research-roadmap.md`.

# Durable execution, interruption and external actions

## Work state machine
`planned -> ready / running` (an atomic claim can move planned directly to running). `ready -> running / blocked / cancelled`. `running -> waiting / review / blocked / failed / cancelled`. `waiting -> running / blocked / cancelled`. `review -> running / completed / blocked / cancelled`. `blocked|failed -> ready / cancelled`. `completed|cancelled` are terminal.

Only an unowned planned or ready task with completed dependencies may be claimed. `finish` is the exclusive path to completed and requires a current passing gate.

## Atomic persistence
Mutating CLI commands use SQLite `BEGIN IMMEDIATE`, materialized records and an event in the same transaction. This avoids most local control-state partial writes. Database and actual external files/services do not share a transaction, so record side effects explicitly and reconcile on restart.

## Action state protocol
1. Register a unique action ID and idempotency key before a side effect. This records intent only.
2. Ensure host-level permission for the exact action, resource, destination, cost, privacy and time. The CLI does not authenticate authorization.
3. Set state to `in_flight` and commit before sending the external request.
4. Send the request through the approved host tool, using the same idempotency key if the provider supports it.
5. Observe the provider's actual response and final state. Record `confirmed` only after verification, `failed` after verified failure, `uncertain` when ambiguous.
6. After any crash, search the provider using the action ID/idempotency key before retry. If the provider does not support deduplication, require operator review for irreversible actions.

No local log can guarantee exactly-once behavior at an arbitrary external service.

## Recovery contract
Store a checkpoint with summary and actionable next steps. `resume` inspects the latest checkpoint, outstanding actions, current local artifact fingerprints, dependencies, owner/state and audit chain. It returns `ok=false` when a critical blocker is present. A missing checkpoint is an explicit uncertainty, not permission to invent one.

## Journal integrity
Each event hashes canonical event data and the previous event hash. `audit-verify` detects sequence inconsistency and modified event content. This is a local consistency check, **not** trusted timestamping, remote notarization, cryptographic actor identity, or rollback-proof audit storage.

## Disaster recovery
Close live writers and create a consistent database backup with SQLite backup APIs or an offline file copy including coordinated WAL state. Never assume copying only `state.sqlite` while writes are occurring creates a complete snapshot. Store external artifacts separately; after restore, run `audit-verify`, `resume` and actual artifact checks.
