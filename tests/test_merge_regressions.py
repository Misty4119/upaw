"""Regressions for combining the preview and extended v4 distributions."""
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from upaw.core import WorkflowError, init
from upaw.routing import RouteError, choose
from upaw.v4 import migrate_v3

ROOT = Path(__file__).resolve().parents[1]
CMD = [sys.executable, str(ROOT / "scripts/upaw.py")]


class MergeCompatibilityTests(unittest.TestCase):
    def test_route_demo_compatible_and_read_only(self):
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run([*CMD, "--workspace", temp, "route-demo"],
                                    capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            body = json.loads(result.stdout)
            self.assertTrue(body["ok"])
            self.assertFalse(body["write_performed"])
            self.assertEqual(len(body["cases"]), 4)
            self.assertEqual(body["cases"]["critical_small_action"]["execution"],
                             "blocked-needs-host-enforced-permission")
            self.assertFalse((Path(temp) / ".upaw").exists())

    def test_strict_route_rejects_misspelled_permissions_and_risk(self):
        for signals in ({"risk": "low", "scope_authorisation": True},
                        {"risk": "critical", "external_side_effects": False}):
            with self.subTest(signals=signals), self.assertRaises(RouteError):
                choose(signals)

    def test_migration_rejects_symlink_backup_folder(self):
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            work = Path(temp)
            init(work)
            db = work / ".upaw" / "state.sqlite"
            con = sqlite3.connect(db)
            for table in ("task_checkpoints", "routes", "tasks"):
                con.execute(f"DROP TABLE {table}")
            con.execute("UPDATE meta SET val='1' WHERE key='schema_version'")
            con.commit()
            con.close()
            (work / ".upaw" / "backups").symlink_to(outside, target_is_directory=True)
            with self.assertRaises(WorkflowError):
                migrate_v3(work)
            self.assertFalse(list(Path(outside).iterdir()))


if __name__ == "__main__":
    unittest.main()
