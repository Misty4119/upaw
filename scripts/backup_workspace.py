#!/usr/bin/env python3
"""Create a private, standalone SQLite backup without changing UPAW records.

This is a database-only backup, not a copy of workspace artifacts, candidate
files, credentials or external provider state. Stop writers for an operational
backup/migration. SQLite's online backup API includes committed WAL contents;
raw copying of state.sqlite may omit them. Publication uses an atomic, exclusive
hard link on the output filesystem and fails safely if it is unsupported.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from upaw.core import WorkflowError, file_digest, require
from upaw.distribution import no_symlink_chain


def _core_schema(connection):
    row = connection.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()
    require(row is not None and row[0] in ("1", "2"), "Existing UPAW schema 1 or 2 database required")
    return int(row[0])


def backup_workspace(workspace, output, *, timeout_seconds=30):
    """Copy a committed database snapshot to a NEW file outside the workspace."""
    require(type(timeout_seconds) is int and 1 <= timeout_seconds <= 600,
            "timeout_seconds must be an integer from 1 to 600")
    workspace = no_symlink_chain(workspace)
    require(workspace.is_dir(), "Workspace must be an existing directory")
    database = no_symlink_chain(workspace / ".upaw" / "state.sqlite")
    require(database.is_file() and database.is_relative_to(workspace),
            "Existing in-workspace .upaw/state.sqlite required; no initialization performed")
    output = no_symlink_chain(output)
    require(not output.is_relative_to(workspace), "Backup output must be outside the source workspace")
    require(output.parent.is_dir(), "Backup output parent must be an existing directory")
    require(not output.exists(), "Backup destination already exists; choose a new file")

    started = time.monotonic()
    deadline = started + timeout_seconds
    source = sqlite3.connect(database.as_uri() + "?mode=ro", uri=True, timeout=min(timeout_seconds, 5))
    temporary = None
    destination = None
    try:
        source.execute("PRAGMA query_only=ON")
        _core_schema(source)
        source.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
        require(source.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
                "Source database integrity check failed")
        fd, name = tempfile.mkstemp(prefix=".upaw-backup-", suffix=".sqlite", dir=output.parent)
        temporary = Path(name)
        os.close(fd)  # mkstemp creates the private staging file with mode 0600.
        destination = sqlite3.connect(temporary.as_uri() + "?mode=rw", uri=True, timeout=5)

        def progress(status, remaining, total):
            require(time.monotonic() < deadline,
                    "Backup exceeded its time budget; source was not changed")

        source.backup(destination, pages=256, progress=progress, sleep=0.05)
        destination.set_progress_handler(lambda: int(time.monotonic() >= deadline), 1000)
        # Make the resulting .sqlite independently usable without WAL/SHM files.
        mode = destination.execute("PRAGMA journal_mode=DELETE").fetchone()[0]
        require(mode == "delete", "Could not make the backup a standalone SQLite file")
        require(destination.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
                "Backup database integrity check failed")
        copied_schema = _core_schema(destination)
        destination.close()
        destination = None
        temporary.chmod(0o600)
        with temporary.open("r+b") as handle:
            os.fsync(handle.fileno())
        content_hash, size = file_digest(temporary)
        require(time.monotonic() < deadline, "Backup exceeded its time budget before publication")
        no_symlink_chain(output)
        # link() is atomic and refuses any existing target, including a concurrent
        # creator. It never overwrites a previously published backup.
        os.link(temporary, output, follow_symlinks=False)
        return {"ok": True, "backup": str(output), "sha256": content_hash, "bytes": size,
                "source_core_schema": copied_schema, "database_only": True,
                "source_logical_write_performed": False, "committed_wal_included": True,
                "supporting_files_copied": False,
                "limits": "Snapshot covers SQLite records only. Preserve referenced artifacts and candidate files separately. Reconcile external effects before replay. SQLite may use transient shared-memory bookkeeping."}
    finally:
        if destination is not None:
            destination.close()
        source.close()
        if temporary is not None:
            temporary.unlink(missing_ok=True)
            for suffix in ("-journal", "-wal", "-shm"):
                Path(str(temporary) + suffix).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout-seconds", type=int, default=30)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(backup_workspace(args.workspace, args.output, timeout_seconds=args.timeout_seconds),
                         ensure_ascii=False, indent=2))
        return 0
    except (WorkflowError, sqlite3.Error, OSError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
