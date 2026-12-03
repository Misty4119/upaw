---
name: upaw-pattern-migrate
description: Move data or behavior between contracts with explicit invariants, backups, cutover conditions and rollback.
license: Apache-2.0
metadata:
  version: "4.2.1"
---

# S2 — Migrate pattern

Identify old and new contracts, owners, affected resources, invariants and irreversible steps. Verify the actual baseline and prepare a usable backup or rollback before mutation.

Use a dry run or representative isolated test where useful. Check completeness, consistency, compatibility and the target behavior before cutover. Quiesce conflicting writers when required by the system; do not assume a local file copy is a valid live database backup.

Use existing authority within scope, and obtain any genuinely missing cutover approval. Reconcile ambiguous effects before retrying. See [recovery](references/05-recovery-and-continuity.md) and [evidence](references/04-evidence-and-evaluation.md).
