"""Portable distribution integrity, path isolation and deterministic-byte tests."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import stat
import tempfile
import unittest
import warnings
import zipfile

from upaw.core import VERSION, WorkflowError
from upaw.distribution import (PACKAGE, SINGLE_NAME, FIXED_TIME, check_markdown_links,
    check_text_safety, collect_source, export_single_skill, manifest_for, safe_relative,
    single_skill_members, strict_json, verify_archive, verify_manifest, zip_bytes)


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("upaw_test_build_release", ROOT / "scripts" / "build_release.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def fixture(root):
    root = Path(root).resolve()
    root.mkdir()
    (root / "references").mkdir()
    (root / "assets").mkdir()
    (root / "skills" / "fixture-child").mkdir(parents=True)
    (root / "SKILL.md").write_text("---\nname: " + PACKAGE + "\ndescription: Test fixture only.\nmetadata:\n  version: \"" + VERSION + "\"\n---\n# Main\n")
    (root / "PORTABLE.en.md").write_text("# Portable\nRead [Guide](references/guide.md).\n")
    (root / "PORTABLE.zh-TW.md").write_text("# 可攜版本\n閱讀[指南](references/guide.md)。\n")
    (root / "references" / "guide.md").write_text("# Guide\nUse [Template](../assets/template.md).\n")
    (root / "assets" / "template.md").write_text("# Template\nRecord observation and evidence.\n")
    (root / "skills" / "fixture-child" / "SKILL.md").write_text("---\nname: fixture-child\ndescription: Fixture.\nmetadata:\n  version: \"" + VERSION + "\"\n---\nRead [Guide](../../references/guide.md).\n")
    (root / "LICENSE").write_text("Apache License 2.0\n")
    (root / "NOTICE").write_text("Project notice\n")
    (root / "pyproject.toml").write_text('[project]\nname="' + PACKAGE + '"\nversion="' + VERSION + '"\nlicense="Apache-2.0"\nlicense-files=["LICENSE", "NOTICE"]\ndependencies=[]\n')
    (root / "plugin.json").write_text(json.dumps({"$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
                                                   "name": "upaw", "version": VERSION}))
    (root / "MANIFEST.json").write_text(json.dumps(manifest_for(root, collect_source(root))))
    return root


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.parent = Path(self.tmp.name)
        self.root = fixture(self.parent / "arbitrary-reconciled-skill-id")

    def test_manifest_normalizes_root_alias_before_deriving_relative_paths(self):
        files = collect_source(self.root)
        aliased_root = self.root.parent / "not-created" / ".." / self.root.name
        manifest = manifest_for(aliased_root, files)
        paths = {entry["path"] for entry in manifest["files"]}
        self.assertIn("assets/template.md", paths)

    def test_single_export_is_exactly_one_entry_with_selfcontained_links(self):
        result = export_single_skill(self.parent / "single.zip", source=self.root)
        path = Path(result["path"])
        self.assertEqual(result["sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
        self.assertEqual(result["bytes"], path.stat().st_size)
        self.assertEqual(result["skill_entries"], 1)
        self.assertFalse(result["installed"])
        self.assertFalse(result["runtime_included"])
        out = verify_archive(path, single_skill=True)
        self.assertEqual(out["files"], 6)
        self.assertEqual(out["markdown_links"], 3)
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            self.assertEqual(sum(name.endswith("SKILL.md") for name in names), 1)
            self.assertIn(PACKAGE + "/SKILL.md", names)
            self.assertNotIn(PACKAGE + "/PORTABLE.en.md", names)
            self.assertNotIn(PACKAGE + "/pyproject.toml", names)

    def test_single_export_strips_old_frontmatter_before_adding_current(self):
        (self.root / "PORTABLE.en.md").write_text("---\nname: wrong-old-name\n---\n# Portable\n")
        body = single_skill_members(self.root)["SKILL.md"].decode()
        self.assertEqual(body.count("\nname:"), 1)
        self.assertNotIn("wrong-old-name", body)
        self.assertIn('version: "' + VERSION + '"', body)

    def test_output_refuses_existing_file_and_preserves_it(self):
        output = self.parent / "single.zip"
        output.write_bytes(b"existing-output")
        with self.assertRaises(WorkflowError):
            export_single_skill(output, source=self.root)
        self.assertEqual(output.read_bytes(), b"existing-output")

    def test_output_refuses_source_recursion_and_missing_parent(self):
        for output in (self.root / "loop.zip", self.parent / "absent" / "single.zip"):
            with self.subTest(output=output), self.assertRaises(WorkflowError):
                export_single_skill(output, source=self.root)
            self.assertFalse(output.exists())

    def test_output_symlink_and_symlinked_parent_are_rejected(self):
        actual = self.parent / "actual"
        actual.mkdir()
        alias = self.parent / "alias"
        alias.symlink_to(actual, target_is_directory=True)
        with self.assertRaises(WorkflowError):
            export_single_skill(alias / "single.zip", source=self.root)
        existing = self.parent / "link.zip"
        existing.symlink_to(self.parent / "target.zip")
        with self.assertRaises(WorkflowError):
            export_single_skill(existing, source=self.root)

    def test_selected_source_symlink_and_duplicate_skill_entry_are_rejected(self):
        link = self.root / "references" / "linked.md"
        link.symlink_to(self.root / "assets" / "template.md")
        with self.assertRaises(WorkflowError):
            single_skill_members(self.root)
        link.unlink()
        (self.root / "references" / "SKILL.md").write_text("# Another skill\n")
        with self.assertRaises(WorkflowError):
            single_skill_members(self.root)

    def test_missing_or_escaping_portable_link_is_rejected(self):
        for target in ("missing.md", "../outside.md", "scripts/runtime.py"):
            (self.root / "PORTABLE.en.md").write_text("[Missing](" + target + ")\n")
            with self.subTest(target=target), self.assertRaises(WorkflowError):
                single_skill_members(self.root)

    def test_markdown_examples_do_not_count_as_broken_document_links(self):
        content = b"# Guide\n`[literal](not-a-file.md)`\n```markdown\n[example](missing.md)\n```\n[good](good.md#part)\n[web](https://example.com/no-file)\n"
        self.assertEqual(check_markdown_links({"README.md": content, "good.md": b"# Part\n"}), 1)
        self.assertEqual(check_markdown_links({"README.md": b"[x][guide]\n[guide]: good.md\n", "good.md": b"# Guide"}), 1)

    def test_markdown_decoded_traversal_link_is_rejected(self):
        with self.assertRaises(WorkflowError):
            check_markdown_links({"SKILL.md": b"[out](%2e%2e/outside.md)"})

    def test_safe_relative_rejects_paths_outside_canonical_package(self):
        for name in ("../a", "/a", "a/../b", "a//b", "a/./b", "a\\b", "C:/a", "a\x00b", ""):
            with self.subTest(name=name), self.assertRaises(WorkflowError):
                safe_relative(name)

    def test_complete_build_uses_canonical_top_folder_and_contains_single_zip(self):
        result = builder.build(self.parent / "complete.zip", root=self.root, refresh_manifest=True)
        self.assertTrue(verify_archive(result, require_manifest=True)["ok"])
        self.assertGreater(verify_manifest(self.root), 4)
        with zipfile.ZipFile(result) as archive:
            self.assertTrue(all(name.startswith(PACKAGE + "/") for name in archive.namelist()))
            nested = archive.read(PACKAGE + "/distributions/" + SINGLE_NAME)
            self.assertTrue(verify_archive(io.BytesIO(nested), single_skill=True)["ok"])
            for entry in archive.infolist():
                self.assertEqual(entry.date_time, FIXED_TIME)
                self.assertEqual(stat.S_IMODE(entry.external_attr >> 16), 0o644)
            self.assertIn(PACKAGE + "/src/upaw/bundled/references/guide.md", archive.namelist())

    def test_rebuild_produces_identical_archive_bytes(self):
        first = builder.build(self.parent / "first.zip", root=self.root, refresh_manifest=True)
        second = builder.build(self.parent / "second.zip", root=self.root)
        self.assertEqual(first.read_bytes(), second.read_bytes())
        single_a = export_single_skill(self.parent / "single-a.zip", source=self.root)
        single_b = export_single_skill(self.parent / "single-b.zip", source=self.root)
        self.assertEqual(single_a["sha256"], single_b["sha256"])

    def test_build_refuses_existing_output_before_mutating_source(self):
        output = self.parent / "already.zip"
        output.write_bytes(b"retain")
        manifest = (self.root / "MANIFEST.json").read_bytes()
        with self.assertRaises(WorkflowError):
            builder.build(output, root=self.root)
        self.assertEqual(output.read_bytes(), b"retain")
        self.assertEqual((self.root / "MANIFEST.json").read_bytes(), manifest)
        self.assertFalse((self.root / "distributions").exists())

    def test_build_refuses_recursive_output(self):
        with self.assertRaises(WorkflowError):
            builder.build(self.root / "recursive.zip", root=self.root)
        self.assertFalse((self.root / "recursive.zip").exists())

    def test_parent_path_segments_cannot_bypass_source_output_boundary(self):
        extra = self.parent / "extra"
        extra.mkdir()
        disguised = extra / ".." / self.root.name / "recursive.zip"
        with self.assertRaises(WorkflowError):
            export_single_skill(disguised, source=self.root)
        with self.assertRaises(WorkflowError):
            builder.build(disguised, root=self.root)
        self.assertFalse((self.root / "recursive.zip").exists())

    def test_build_rejects_runtime_dependency_before_writing_distribution(self):
        config = self.root / "pyproject.toml"
        config.write_text(config.read_text().replace("dependencies=[]", 'dependencies=["unexpected-package"]'))
        with self.assertRaises(WorkflowError):
            builder.build(self.parent / "unsafe.zip", root=self.root)
        self.assertFalse((self.root / "distributions").exists())

    def test_manifest_rejects_changed_bytes_added_files_and_missing_files(self):
        builder.build(self.parent / "baseline.zip", root=self.root, refresh_manifest=True)
        path = self.root / "assets" / "template.md"
        original = path.read_bytes()
        path.write_bytes(b"changed")
        with self.assertRaises(WorkflowError):
            verify_manifest(self.root)
        path.write_bytes(original)
        extra = self.root / "extra.md"
        extra.write_text("not inventoried")
        with self.assertRaises(WorkflowError):
            verify_manifest(self.root)
        extra.unlink()
        path.unlink()
        with self.assertRaises(WorkflowError):
            verify_manifest(self.root)

    def test_manifest_rejects_duplicate_and_noncanonical_entries(self):
        files = collect_source(self.root)
        manifest = manifest_for(self.root, files)
        for mutate in (lambda m: m["files"].append(m["files"][0].copy()),
                       lambda m: m["files"][0].update(path="../outside.md"),
                       lambda m: m["files"][0].update(bytes=True)):
            bad = json.loads(json.dumps(manifest))
            mutate(bad)
            (self.root / "MANIFEST.json").write_text(json.dumps(bad))
            with self.assertRaises(WorkflowError):
                verify_manifest(self.root)

    def test_local_agent_execution_state_is_excluded_from_source_packages(self):
        local_files = (
            self.root / ".superpowers" / "sdd" / "private-progress.md",
            self.root / ".worktrees" / "other-checkout" / "private-note.md",
            self.root / ".agents" / "skills" / "private-install" / "SKILL.md",
            self.root / "docs" / "superpowers" / "plans" / "local-plan.md",
        )
        for local in local_files:
            local.parent.mkdir(parents=True)
            local.write_text("Private execution state.\n", encoding="utf-8")
        marketplace = self.root / ".agents" / "plugins" / "marketplace.json"
        marketplace.parent.mkdir(parents=True)
        marketplace.write_text('{"name":"fixture-marketplace"}\n', encoding="utf-8")

        collected = {path.relative_to(self.root).as_posix()
                     for path in collect_source(self.root, allow_new_files=True)}

        self.assertNotIn(".superpowers/sdd/private-progress.md", collected)
        self.assertNotIn(".worktrees/other-checkout/private-note.md", collected)
        self.assertNotIn(".agents/skills/private-install/SKILL.md", collected)
        self.assertNotIn("docs/superpowers/plans/local-plan.md", collected)
        self.assertIn(".agents/plugins/marketplace.json", collected)


    def test_source_symlinks_and_unexpected_native_executable_are_rejected(self):
        link = self.root / "untrusted.md"
        link.symlink_to(self.root / "assets" / "template.md")
        with self.assertRaises(WorkflowError):
            collect_source(self.root)
        link.unlink()
        executable = self.root / "hidden.txt"
        executable.write_bytes(b"\x7fELFnot-source")
        with self.assertRaises(WorkflowError):
            collect_source(self.root)
        executable.unlink()
        (self.root / "native.so").write_bytes(b"not-needed")
        with self.assertRaises(WorkflowError):
            collect_source(self.root)

    def test_only_declared_promotion_media_is_allowed(self):
        assets = self.root / "site" / "assets"
        assets.mkdir(parents=True)
        allowed = {
            "upaw-social-card.png": b"\x89PNG\r\n\x1a\nfixture",
            "upaw-workflow-art.png": b"\x89PNG\r\n\x1a\nfixture",
            "upaw-workflow-diagram.png": b"\x89PNG\r\n\x1a\nfixture",
            "upaw-workflow-diagram.zh-TW.png": b"\x89PNG\r\n\x1a\nfixture",
            "upaw-overview-poster.png": b"\x89PNG\r\n\x1a\nfixture",
            "upaw-overview-15s.mp4": b"\x00\x00\x00\x18ftypisomfixture",
            "upaw-overview.en.vtt": b"WEBVTT\n",
            "upaw-overview.zh-TW.vtt": b"WEBVTT\n",
        }
        for name, content in allowed.items():
            (assets / name).write_bytes(content)
        collected = {path.relative_to(self.root).as_posix()
                     for path in collect_source(self.root, allow_new_files=True)}
        for name in allowed:
            self.assertIn(f"site/assets/{name}", collected)

        unexpected = assets / "extra-image.png"
        unexpected.write_bytes(b"not a release image")
        with self.assertRaises(WorkflowError):
            collect_source(self.root, allow_new_files=True)

    def test_historical_single_skill_archives_stay_out_of_new_complete_packages(self):
        old_archive = self.root / "distributions" / "UPAW-v4.2.2-Single-Skill.zip"
        old_archive.parent.mkdir()
        old_archive.write_bytes(b"historical published artifact")
        files = {path.relative_to(self.root).as_posix()
                 for path in collect_source(self.root, allow_new_files=True)}
        self.assertNotIn("distributions/UPAW-v4.2.2-Single-Skill.zip", files)

        unexpected = old_archive.with_name("unrelated.zip")
        unexpected.write_bytes(b"not an approved historical artifact")
        with self.assertRaises(WorkflowError):
            collect_source(self.root, allow_new_files=True)

    def test_runtime_state_and_python_caches_are_excluded(self):
        (self.root / ".upaw").mkdir()
        (self.root / ".upaw" / "state.sqlite").write_bytes(b"private")
        (self.root / "__pycache__").mkdir()
        (self.root / "__pycache__" / "x.pyc").write_bytes(b"cache")
        result = builder.build(self.parent / "clean.zip", root=self.root, refresh_manifest=True)
        with zipfile.ZipFile(result) as archive:
            self.assertFalse(any(".upaw/" in p or "__pycache__" in p for p in archive.namelist()))

    def test_private_reports_are_never_added_to_complete_distribution(self):
        report_dir = self.root / "reports"
        report_dir.mkdir()
        (report_dir / "recovery-handoff.zh-TW.md").write_text("private task state")
        result = builder.build(self.parent / "without-private-reports.zip", root=self.root,
                               refresh_manifest=True)
        with zipfile.ZipFile(result) as archive:
            self.assertFalse(any("/reports/" in name for name in archive.namelist()))
        manifest = json.loads((self.root / "MANIFEST.json").read_text())
        self.assertFalse(any(entry["path"].startswith("reports/") for entry in manifest["files"]))

    def test_nested_ignored_markdown_never_enters_single_skill_or_runtime_bundle(self):
        for folder in (".upaw-local", "reports", ".codex"):
            private = self.root / "references" / folder
            private.mkdir()
            (private / "private-task.md").write_text("private task state")
        members = single_skill_members(self.root)
        self.assertFalse(any(".upaw-local" in name or "/reports/" in name or "/.codex/" in name
                             for name in members))
        result = builder.build(self.parent / "without-nested-private.zip", root=self.root,
                               refresh_manifest=True)
        with zipfile.ZipFile(result) as archive:
            names = archive.namelist()
            self.assertFalse(any(".upaw-local" in name or "/reports/" in name or "/.codex/" in name
                                 for name in names))

    def test_unlisted_source_file_requires_explicit_manifest_refresh(self):
        builder.build(self.parent / "baseline.zip", root=self.root, refresh_manifest=True)
        (self.root / "local-notes.md").write_text("not approved for release")
        with self.assertRaises(WorkflowError):
            builder.build(self.parent / "must-not-build.zip", root=self.root)
        self.assertFalse((self.parent / "must-not-build.zip").exists())

    def test_single_skill_contains_license_and_spdx_frontmatter(self):
        (self.root / "LICENSE").write_text("Apache License 2.0\n")
        members = single_skill_members(self.root)
        self.assertIn("LICENSE", members)
        self.assertIn("NOTICE", members)
        self.assertIn("\nlicense: Apache-2.0\n", members["SKILL.md"].decode())

    def test_complete_build_generates_installable_primary_skill_directory(self):
        (self.root / "LICENSE").write_text("Apache License 2.0\n")
        (self.root / ".gitignore").write_text("reports/\n")
        result = builder.build(self.parent / "with-primary-skill.zip", root=self.root,
                               refresh_manifest=True)
        skill = self.root / "skills" / PACKAGE / "SKILL.md"
        self.assertTrue(skill.is_file())
        self.assertTrue((skill.parent / "references" / "guide.md").is_file())
        self.assertTrue((skill.parent / "LICENSE").is_file())
        self.assertTrue((skill.parent / "NOTICE").is_file())
        component = self.root / "skills" / "fixture-child"
        self.assertTrue((component / "references" / "guide.md").is_file())
        self.assertTrue((component / "assets" / "template.md").is_file())
        self.assertIn("references/guide.md", (component / "SKILL.md").read_text())
        self.assertNotIn("../../references/guide.md", (component / "SKILL.md").read_text())
        with zipfile.ZipFile(result) as archive:
            names = archive.namelist()
            self.assertIn(PACKAGE + "/LICENSE", names)
            self.assertIn(PACKAGE + "/NOTICE", names)
            self.assertIn(PACKAGE + "/.gitignore", names)
            self.assertIn(PACKAGE + "/plugin.json", names)
            self.assertIn(PACKAGE + "/skills/fixture-child/references/guide.md", names)

    def test_explicit_manifest_refresh_adds_new_source_file(self):
        builder.build(self.parent / "before-refresh.zip", root=self.root, refresh_manifest=True)
        (self.root / "docs" ).mkdir()
        (self.root / "docs" / "new-guide.md").write_text("approved release content")
        result = builder.build(self.parent / "after-refresh.zip", root=self.root,
                               refresh_manifest=True)
        manifest = json.loads((self.root / "MANIFEST.json").read_text())
        self.assertIn("docs/new-guide.md", {entry["path"] for entry in manifest["files"]})
        with zipfile.ZipFile(result) as archive:
            self.assertIn(PACKAGE + "/docs/new-guide.md", archive.namelist())

    def test_release_metadata_files_are_accepted_and_archived(self):
        (self.root / "LICENSE").write_text("Apache License 2.0\n")
        (self.root / "NOTICE").write_text("Project notice\n")
        (self.root / ".gitignore").write_text("reports/\n")
        (self.root / ".gitattributes").write_text("* text=auto eol=lf\n")
        files = collect_source(self.root, allow_new_files=True)
        names = {path.relative_to(self.root).as_posix() for path in files}
        self.assertTrue({"LICENSE", "NOTICE", ".gitignore", ".gitattributes"}.issubset(names))

    def test_archive_rejects_outside_members_duplicates_and_symlinks(self):
        for kind in ("outside", "duplicate", "symlink", "executable"):
            stream = io.BytesIO()
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                with zipfile.ZipFile(stream, "w") as archive:
                    name = "../escape.md" if kind == "outside" else PACKAGE + "/SKILL.md"
                    entry = zipfile.ZipInfo(name)
                    if kind == "symlink":
                        entry.external_attr = (stat.S_IFLNK | 0o644) << 16
                    elif kind == "executable":
                        entry.external_attr = (stat.S_IFREG | 0o755) << 16
                    archive.writestr(entry, b"# Fixture")
                    if kind == "duplicate":
                        archive.writestr(entry, b"# Duplicate")
            with self.subTest(kind=kind), self.assertRaises(WorkflowError):
                verify_archive(io.BytesIO(stream.getvalue()))

    def test_archive_validator_rejects_ignored_private_paths_even_with_valid_archive_shape(self):
        for path in ("reports/private-task.md", ".superpowers/sdd/progress.md",
                     ".worktrees/other-checkout/notes.md",
                     "docs/superpowers/plans/private-plan.md"):
            with self.subTest(path=path):
                payload = zip_bytes({PACKAGE + "/" + path: b"private task state"})
                with self.assertRaisesRegex(WorkflowError, "Ignored local resource"):
                    verify_archive(io.BytesIO(payload))

    def test_archive_manifest_detects_corrupt_member(self):
        files = collect_source(self.root)
        manifest = manifest_for(self.root, files)
        contents = {PACKAGE + "/" + p.relative_to(self.root).as_posix(): p.read_bytes() for p in files}
        contents[PACKAGE + "/assets/template.md"] = b"changed after hashing"
        contents[PACKAGE + "/MANIFEST.json"] = json.dumps(manifest).encode()
        with self.assertRaises(WorkflowError):
            verify_archive(io.BytesIO(zip_bytes(contents)), require_manifest=True)

    def test_nonfinite_and_duplicate_json_are_rejected(self):
        for value in ('{"a": 1, "a": 2}', '{"value": NaN}', '{"value": Infinity}',
                      '{"value": 1e999}', '{"value": -1e999}'):
            with self.subTest(value=value), self.assertRaises(WorkflowError):
                strict_json(value)

    def test_text_scan_reports_fake_credential_and_private_path(self):
        examples = ["ghp_" + "A" * 40, "AKIA" + "A" * 16,
                    "/" + "workspace/scratch/" + "private-user-project"]
        for example in examples:
            with self.subTest(example=example[:8]), self.assertRaises(WorkflowError):
                check_text_safety({"example.md": example.encode()})


class MarketplaceManifestTests(unittest.TestCase):
    def setUp(self):
        self.root = ROOT

    def load_json(self, relative):
        return json.loads((self.root / relative).read_text(encoding="utf-8"))

    def test_codex_marketplace_pins_the_root_plugin_to_this_release(self):
        marketplace = self.load_json(".agents/plugins/marketplace.json")

        self.assertEqual(marketplace["name"], "upaw")
        self.assertEqual(marketplace["interface"]["displayName"], "Universal Persistent Agent Workflow")
        self.assertEqual(len(marketplace["plugins"]), 1)
        plugin = marketplace["plugins"][0]
        self.assertEqual(plugin["name"], "upaw")
        self.assertEqual(plugin["source"], {
            "source": "url",
            "url": "https://github.com/Misty4119/upaw.git",
            "ref": "v" + VERSION,
        })
        self.assertEqual(plugin["policy"], {"installation": "AVAILABLE", "authentication": "ON_INSTALL"})
        self.assertEqual(plugin["category"], "Productivity")

    def test_claude_marketplace_loads_the_root_plugin_and_default_skill_tree(self):
        marketplace = self.load_json(".claude-plugin/marketplace.json")
        plugin = self.load_json(".claude-plugin/plugin.json")

        self.assertEqual(marketplace["name"], "upaw")
        self.assertEqual(marketplace["owner"]["name"], "Misty4119")
        self.assertEqual(len(marketplace["plugins"]), 1)
        self.assertEqual(marketplace["plugins"][0]["name"], "upaw")
        self.assertEqual(marketplace["plugins"][0]["source"], "./")
        self.assertEqual(plugin["name"], "upaw")
        self.assertEqual(plugin["version"], VERSION)
        self.assertNotIn("skills", plugin)
        self.assertEqual(plugin["icon"], "./plugin-assets/upaw-logo.png")
        self.assertEqual(plugin["documentationUrl"], "https://github.com/Misty4119/upaw/blob/main/docs/README.md")
        self.assertEqual(plugin["supportUrl"], "https://github.com/Misty4119/upaw/issues")
        self.assertEqual(plugin["privacyPolicyUrl"], "https://github.com/Misty4119/upaw/blob/main/PRIVACY.md")
        self.assertEqual(plugin["termsOfServiceUrl"], "https://github.com/Misty4119/upaw/blob/main/TERMS.md")
        self.assertTrue((self.root / plugin["icon"][2:]).is_file())
        self.assertEqual(len(list((self.root / "skills").glob("*/SKILL.md"))), 27)


if __name__ == "__main__":
    unittest.main()
