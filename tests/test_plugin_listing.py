"""OpenAI Agent Plugin listing metadata and source asset checks."""
import json
import importlib.util
import io
from pathlib import Path
import struct
import tempfile
import unittest
from urllib.parse import urlsplit
import zipfile

from upaw.core import VERSION


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("upaw_openai_plugin_builder", ROOT / "scripts" / "build_openai_plugin.py")
plugin_builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plugin_builder)


class OpenAIPluginListingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plugin = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        cls.openai = cls.plugin["extensions"]["com.openai"]
        cls.interface = cls.openai["interface"]

    def test_required_listing_fields_match_submission_limits(self):
        self.assertEqual(self.plugin["version"], VERSION)
        self.assertTrue(self.interface["displayName"])
        self.assertLessEqual(len(self.interface["displayName"]), 30)
        self.assertTrue(self.interface["shortDescription"])
        self.assertLessEqual(len(self.interface["shortDescription"]), 30)
        self.assertTrue(self.interface["longDescription"])
        self.assertLessEqual(len(self.interface["longDescription"]), 4000)
        self.assertTrue(self.interface["developerName"])
        self.assertLessEqual(len(self.interface["developerName"]), 80)
        self.assertIn(self.interface["category"], {
            "Business & Operations", "Communication", "Creativity", "Data & Analytics",
            "Developer Tools", "Education & Research", "Entertainment", "Finance",
            "Healthcare", "Other", "Productivity", "Scientific Research", "Security", "Travel",
        })
        for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
            with self.subTest(field=field):
                parsed = urlsplit(self.interface[field])
                self.assertEqual(parsed.scheme, "https")
                self.assertTrue(parsed.netloc)
        self.assertTrue(1 <= len(self.interface["capabilities"]) <= 20)
        self.assertTrue(all(0 < len(value) <= 120 for value in self.interface["capabilities"]))
        prompts = self.interface["defaultPrompt"]
        self.assertTrue(1 <= len(prompts) <= 3)
        self.assertTrue(all(0 < len(value) <= 128 and "\n" not in value for value in prompts))

    def test_country_commerce_and_chinese_publication_metadata_are_explicit(self):
        publication = self.openai["publication"]
        self.assertEqual(publication["countries"], [])
        self.assertTrue(publication["release_notes"])
        translation = publication["translations"]["zh-TW"]
        self.assertTrue(translation["subtitle"])
        self.assertLessEqual(len(translation["subtitle"]), 30)
        self.assertTrue(translation["description"])
        self.assertLessEqual(len(translation["description"]), 4000)
        self.assertIs(self.openai["review"]["commerce"], False)
        self.assertTrue(self.openai["review"]["commerce_description"])
        self.assertGreaterEqual(len(self.openai["review"]["prompts"]), 2)

    def test_listing_icons_are_real_square_pngs_at_submission_dimensions(self):
        for field, minimum in (("logo", 256), ("composerIcon", 48),
                               ("logoDark", 256), ("composerIconDark", 48)):
            with self.subTest(field=field):
                relative = self.interface[field]
                self.assertTrue(relative.startswith("./plugin-assets/"))
                path = (ROOT / relative[2:]).resolve()
                self.assertTrue(path.is_relative_to(ROOT.resolve()))
                data = path.read_bytes()
                self.assertLessEqual(len(data), 5 * 1024 * 1024)
                self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"))
                width, height = struct.unpack(">II", data[16:24])
                self.assertEqual(width, height)
                self.assertGreaterEqual(width, minimum)

    def test_submission_archive_is_minimal_root_plugin_with_all_27_skills(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / f"UPAW-v{VERSION}-OpenAI-Plugin.zip"
            plugin_builder.build(output, root=ROOT)
            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
                self.assertIsNone(archive.testzip())
                self.assertIn("plugin.json", names)
                self.assertIn("skills/universal-persistent-agent-workflow/SKILL.md", names)
                self.assertIn("plugin-assets/upaw-logo.png", names)
                self.assertIn("plugin-assets/upaw-logo-dark.png", names)
                self.assertIn("PRIVACY.md", names)
                self.assertIn("TERMS.md", names)
                self.assertEqual(sum(name.startswith("skills/") and name.endswith("/SKILL.md")
                                     for name in names), 27)
                self.assertFalse(any(name.startswith("universal-persistent-agent-workflow/")
                                     for name in names))
                self.assertFalse(any(name.endswith(".py") or name.startswith(".github/")
                                     or name.startswith("tests/") for name in names))
                self.assertEqual(json.loads(archive.read("plugin.json"))["version"], VERSION)
            second = Path(directory) / f"UPAW-v{VERSION}-OpenAI-Plugin-copy.zip"
            plugin_builder.build(second, root=ROOT)
            self.assertEqual(output.read_bytes(), second.read_bytes())


if __name__ == "__main__":
    unittest.main()
