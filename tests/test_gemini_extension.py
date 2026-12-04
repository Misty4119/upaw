"""Gemini CLI extension packaging checks."""
import json
from pathlib import Path
import unittest

from upaw.core import VERSION


ROOT = Path(__file__).resolve().parents[1]


class GeminiExtensionTests(unittest.TestCase):
    def test_extension_manifest_matches_release_and_bundles_all_skills(self):
        manifest = json.loads((ROOT / "gemini-extension.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "upaw")
        self.assertEqual(manifest["version"], VERSION)
        self.assertTrue(manifest["description"])

        skills = sorted((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills), 27)
        self.assertTrue((ROOT / "skills" / "universal-persistent-agent-workflow" / "SKILL.md").is_file())

        # The Gemini package intentionally exposes UPAW skills without enabling
        # hooks, MCP servers, shell commands, or other automatic effects.
        self.assertNotIn("mcpServers", manifest)
        self.assertNotIn("hooks", manifest)
