"""Committed-WAL snapshot and destination isolation tests for database backups."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sqlite3
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from unittest.mock import patch

from upaw.core import Store, WorkflowError, init

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "backup_workspace.py"
spec = importlib.util.spec_from_file_location("upaw_test_backup_workspace", SCRIPT)
backup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backup)


class BackupTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.parent = Path(self.tmp.name)
        self.root = self.parent / "work"
        self.root.mkdir()
        init(self.root)
        self.s = Store(self.root)
        self.addCleanup(self.s.close)
        self.database = self.root / ".upaw" / "state.sqlite"
        self.output = self.parent / "backup.sqlite"
        self.s.conn.execute("PRAGMA wal_autocheckpoint=0")
        self.s.goal_create({"goal_id": "G-before", "title": "Committed WAL fixture", "objective": "Observe database snapshot",
                            "success_criteria": ["Committed state is retained"]})

    def copy(self, **kwargs):
        return backup.backup_workspace(self.root, self.output, **kwargs)

    def test_includes_committed_wal_and_preserves_source_database_and_records(self):
        wal = Path(str(self.database) + "-wal")
        self.assertTrue(wal.is_file())
        self.assertGreater(wal.stat().st_size, 0)
        main_before = self.database.read_bytes()
        wal_before = wal.read_bytes()
        audit_before = self.s.audit_verify()
        result = self.copy()
        self.assertTrue(result["committed_wal_included"])
        self.assertFalse(result["source_logical_write_performed"])
        self.assertEqual(result["sha256"], hashlib.sha256(self.output.read_bytes()).hexdigest())
        self.assertEqual(result["bytes"], self.output.stat().st_size)
        self.assertEqual(self.database.read_bytes(), main_before)
        self.assertEqual(wal.read_bytes(), wal_before)
        self.assertEqual(self.s.audit_verify(), audit_before)
        with closing(sqlite3.connect(self.output)) as copied:
            self.assertEqual(copied.execute("SELECT id FROM goals").fetchone()[0], "G-before")
            self.assertEqual(copied.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(copied.execute("PRAGMA journal_mode").fetchone()[0], "delete")
        self.assertFalse(Path(str(self.output) + "-wal").exists())

    def test_uncommitted_writer_changes_are_not_in_snapshot(self):
        self.s.conn.execute("BEGIN IMMEDIATE")
        self.s.conn.execute("INSERT INTO goals VALUES(?,?,?)", ("G-uncommitted", "{}", "active"))
        try:
            self.copy()
            with closing(sqlite3.connect(self.output)) as copied:
                self.assertEqual(copied.execute("SELECT COUNT(*) FROM goals").fetchone()[0], 1)
                self.assertIsNone(copied.execute("SELECT id FROM goals WHERE id='G-uncommitted'").fetchone())
        finally:
            self.s.conn.rollback()

    def test_database_only_backup_does_not_copy_artifacts_or_candidate_files(self):
        (self.root / "artifact.txt").write_text("user artifact")
        (self.root / ".upaw" / "candidates" / "candidate.txt").write_text("inert candidate")
        result = self.copy()
        self.assertTrue(result["database_only"])
        self.assertFalse(result["supporting_files_copied"])
        self.assertFalse((self.parent / "artifact.txt").exists())
        self.assertTrue((self.root / ".upaw" / "candidates" / "candidate.txt").is_file())

    def test_existing_destination_is_not_overwritten(self):
        self.output.write_bytes(b"retain-existing-backup")
        with self.assertRaises(WorkflowError):
            self.copy()
        self.assertEqual(self.output.read_bytes(), b"retain-existing-backup")
        self.assertFalse(list(self.parent.glob(".upaw-backup-*")))

    def test_destination_inside_source_and_parent_path_disguise_are_rejected(self):
        other = self.parent / "other"
        other.mkdir()
        for output in (self.root / "backup.sqlite", other / ".." / "work" / "backup.sqlite"):
            with self.subTest(output=output), self.assertRaises(WorkflowError):
                backup.backup_workspace(self.root, output)
        self.assertFalse((self.root / "backup.sqlite").exists())

    def test_output_symlinks_are_rejected(self):
        self.output.symlink_to(self.parent / "victim.sqlite")
        with self.assertRaises(WorkflowError):
            self.copy()
        self.assertFalse((self.parent / "victim.sqlite").exists())
        self.output.unlink()
        alias = self.parent / "alias"
        alias.symlink_to(self.parent, target_is_directory=True)
        with self.assertRaises(WorkflowError):
            backup.backup_workspace(self.root, alias / "backup.sqlite")

    def test_source_control_and_database_symlinks_are_rejected(self):
        another = self.parent / "symlink-work"
        another.mkdir()
        (another / ".upaw").symlink_to(self.root / ".upaw", target_is_directory=True)
        with self.assertRaises(WorkflowError):
            backup.backup_workspace(another, self.output)
        (another / ".upaw").unlink()
        (another / ".upaw").mkdir()
        (another / ".upaw" / "state.sqlite").symlink_to(self.database)
        with self.assertRaises(WorkflowError):
            backup.backup_workspace(another, self.output)

    def test_missing_workspace_or_database_never_initializes(self):
        missing = self.parent / "missing"
        with self.assertRaises(WorkflowError):
            backup.backup_workspace(missing, self.output)
        self.assertFalse(missing.exists())
        missing.mkdir()
        with self.assertRaises(WorkflowError):
            backup.backup_workspace(missing, self.output)
        self.assertFalse((missing / ".upaw").exists())
        self.assertFalse(self.output.exists())

    def test_non_sqlite_input_fails_without_publishing_or_deleting_source(self):
        invalid = self.parent / "invalid"
        (invalid / ".upaw").mkdir(parents=True)
        source = invalid / ".upaw" / "state.sqlite"
        source.write_bytes(b"invalid database bytes")
        with self.assertRaises(sqlite3.Error):
            backup.backup_workspace(invalid, self.output)
        self.assertEqual(source.read_bytes(), b"invalid database bytes")
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.parent.glob(".upaw-backup-*")))

    def test_legacy_schema_one_can_be_preserved_before_migration(self):
        with self.s.tx():
            self.s.conn.execute("UPDATE meta SET val='1' WHERE key='schema_version'")
        result = self.copy()
        self.assertEqual(result["source_core_schema"], 1)
        with closing(sqlite3.connect(self.output)) as copied:
            self.assertEqual(copied.execute("SELECT val FROM meta WHERE key='schema_version'").fetchone()[0], "1")

    def test_timeout_argument_is_bounded_and_boolean_is_not_a_number(self):
        for seconds in (0, 601, True, 1.5):
            with self.subTest(seconds=seconds), self.assertRaises(WorkflowError):
                self.copy(timeout_seconds=seconds)
        self.assertFalse(self.output.exists())

    def test_exhausted_time_budget_does_not_publish_partial_backup(self):
        calls = [0]
        def clock():
            calls[0] += 1
            return 0 if calls[0] == 1 else 100
        before = self.s.audit_verify()
        with patch.object(backup.time, "monotonic", side_effect=clock):
            with self.assertRaises((WorkflowError, sqlite3.OperationalError)):
                self.copy(timeout_seconds=1)
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.parent.glob(".upaw-backup-*")))
        self.assertEqual(self.s.audit_verify(), before)

    def test_racing_destination_creator_is_preserved_and_stage_cleaned(self):
        real_link = os.link
        def race(source, target, **kwargs):
            Path(target).write_bytes(b"concurrent-owner")
            return real_link(source, target, **kwargs)
        with patch.object(backup.os, "link", side_effect=race), self.assertRaises(FileExistsError):
            self.copy()
        self.assertEqual(self.output.read_bytes(), b"concurrent-owner")
        self.assertFalse(list(self.parent.glob(".upaw-backup-*")))

    @unittest.skipUnless(os.name == "posix", "POSIX permission bits")
    def test_database_backup_is_private(self):
        self.copy()
        self.assertEqual(stat.S_IMODE(self.output.stat().st_mode), 0o600)

    def test_cli_outputs_json_receipt_for_a_real_backup(self):
        aliased_output = self.parent / "not-created" / ".." / self.output.name
        proc = subprocess.run([sys.executable, str(SCRIPT), "--workspace", str(self.root), "--output", str(aliased_output)],
                              text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertTrue(result["ok"])
        self.assertEqual(Path(result["backup"]).resolve(), aliased_output.resolve())
        self.assertEqual(result["sha256"], hashlib.sha256(self.output.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
