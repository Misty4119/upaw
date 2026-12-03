> Version scope: retained v3/v4.0/v4.1 reference. Where behavior differs, [v4.2 architecture](26-v42-architecture.md), [CLI](27-v42-cli.md), [migration](29-v42-migration-and-compatibility.md) and the [release report](VERIFICATION.md) take precedence. Historical test counts are not this release's results.

# Explicit SQLite Schema Migration: 1 → 2

**Stop all v3/v4 writers before migration.** For existing workspaces, make your own off-machine safe backup first. Verify `.upaw/state.sqlite` is the intended database. The v4 `migrate` command reads schema version 1, performs `PRAGMA integrity_check`, uses SQLite `backup()` to include WAL state in `.upaw/backups/schema1-...sqlite`, then transactionally adds `tasks`, `routes`, `task_checkpoints` and upgrades metadata to schema 2.

```sh
python scripts/upaw.py --workspace /absolute/existing/workspace migrate
python scripts/upaw.py --workspace /absolute/existing/workspace doctor
python scripts/upaw.py --workspace /absolute/existing/workspace audit-verify
```

Never call `init` on an existing `.upaw`. The v4 core refuses to silently open v3 schema and `migrate` rejects existing schema 2. Retain your migration backup and stop if SQL errors occur. SQLite's source/backup transaction boundary is not a guarantee that a concurrently modified live workspace was backed up at the exact migration instant; full exclusive application access is required.

Old human decisions lack the new acceptance snapshot and consequently cannot be blindly relied upon; perform new review/acceptance as necessary. Prior independent reviews may also become stale if action state now participates in the snapshot. Existing event history is retained, with new objects in new tables. Tool confirmations from v3 remain declarations.

Rollback is operationally manual: stop all writers, restore the **verified original backup** in a controlled environment, and use v3 with the old format. Never attempt in-place silent down-migration; any v4 records after migration will not exist in the old backup. Test migration on a copy before production use.
