#!/usr/bin/env python3
"""Read-only package verification; no third-party dependencies or network calls.

Checks identity, structure, local links, generated-resource parity and JSON syntax.
This is not a model benchmark, authenticated provenance proof, or security audit.
"""
import io
import json
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from upaw.core import VERSION, require
from upaw.distribution import (BUNDLE_DIRS, BUNDLE_FILES, PACKAGE, SINGLE_NAME, check_markdown_links,
    check_text_safety, collect_source, strict_json, verify_archive, verify_manifest)
from upaw.routing import TIERS, PATTERNS, DOMAINS
from upaw.skills import catalog, resolve


def _frontmatter(raw, relative, *, root=False):
    require(raw.startswith("---\n") and "\n---\n" in raw[4:], f"Invalid frontmatter: {relative}")
    front = raw.split("---", 2)[1]
    match = re.search(r"(?m)^name:\s*([a-z0-9-]{1,64})\s*$", front)
    require(match is not None, f"Invalid skill name: {relative}")
    name = match.group(1)
    require(name == PACKAGE if root else name == Path(relative).parent.name, f"Skill name/folder mismatch: {relative}")
    description = re.search(r"(?m)^description:\s*(\S[^\n]*)$", front)
    require(description is not None and len(description.group(1)) <= 1024, f"Invalid description: {relative}")
    require(re.search(r"(?m)^license:\s*Apache-2\.0\s*$", front) is not None,
            f"Missing SPDX license metadata: {relative}")
    require(re.search(r"(?m)^metadata:\s*$", front) is not None and
            re.search(r"(?m)^  version:\s*[\"']?" + re.escape(VERSION) + r"[\"']?\s*$", front),
            f"Missing metadata.version {VERSION}: {relative}")
    require(len(raw.splitlines()) <= 500, f"Skill entry exceeds 500-line packaging limit: {relative}")
    return name


def _bundle_parity(members):
    prefix = "src/upaw/bundled/"
    expected = {}
    for rel, content in members.items():
        if any(rel.startswith(name + "/") for name in BUNDLE_DIRS) or rel in BUNDLE_FILES:
            expected[rel] = content
    actual = {rel[len(prefix):]: content for rel, content in members.items() if rel.startswith(prefix)}
    require(set(expected) == set(actual), "Bundled resource inventory differs from canonical sources")
    require(all(actual[name] == content for name, content in expected.items()), "Bundled resource bytes differ from canonical sources")
    return len(expected)


def validate():
    count = verify_manifest(ROOT)
    members = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in collect_source(ROOT)}
    root_name = _frontmatter((ROOT / "SKILL.md").read_text(encoding="utf-8"), "SKILL.md", root=True)
    names = {root_name}
    skills = catalog()["skills"]
    require(len(skills) == 26, "Expected 26 compatibility-preserving subskills")
    source_paths = {entry["path"] for entry in skills}
    primary_dir = f"skills/{PACKAGE}"
    primary_path = f"{primary_dir}/SKILL.md"
    source_skill_files = {rel for rel in members if rel.startswith("skills/") and rel.endswith("/SKILL.md")
                          and rel != primary_path}
    require(source_paths == source_skill_files, "Catalog and source subskill inventory differ")
    all_skill_files = [rel for rel in members if Path(rel).name == "SKILL.md"]
    public_skill_files = [rel for rel in all_skill_files if rel == "SKILL.md" or rel.startswith("skills/")]
    for rel in all_skill_files:
        name = _frontmatter(members[rel].decode("utf-8"), rel, root=rel == "SKILL.md")
        names.add(name)
    require(len(names) == 27, "Expected one primary skill name and 26 unique component skills")
    require(len(public_skill_files) == 28, "Expected the root portable entry plus 27 installable skill entries")
    require(resolve(["media", "science", "recovery"])["skills"][0]["id"] == "constitution",
            "Constitution must resolve first")
    json_count = 0
    for rel, content in members.items():
        if rel.endswith(".json"):
            parsed = strict_json(content.decode("utf-8"))
            json_count += 1
            if rel.endswith(".schema.json"):
                require(isinstance(parsed, dict) and parsed.get("$schema") == "https://json-schema.org/draft/2020-12/schema",
                        f"Unknown schema dialect: {rel}")
        elif rel.endswith(".jsonl"):
            for line in content.decode("utf-8").splitlines():
                if line.strip():
                    strict_json(line)
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    require(project["name"] == PACKAGE and project["version"] == VERSION, "Python package metadata mismatch")
    require(project.get("dependencies", []) == [], "Unexpected runtime dependencies")
    require(project.get("license") == "Apache-2.0" and project.get("license-files") == ["LICENSE", "NOTICE"],
            "Python distribution must declare Apache-2.0 and include LICENSE and NOTICE")
    plugin = strict_json(members["plugin.json"].decode("utf-8"))
    allowed_plugin_fields = {"$schema", "name", "version", "description", "author", "homepage",
                             "repository", "license", "keywords", "extensions"}
    require(set(plugin) <= allowed_plugin_fields and plugin.get("$schema") ==
            "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json", "Invalid Agent Plugins manifest schema")
    require(plugin.get("name") == "upaw" and plugin.get("version") == VERSION and
            plugin.get("license") == "Apache-2.0", "Agent Plugins manifest metadata mismatch")
    codex_plugin = strict_json(members[".codex-plugin/plugin.json"].decode("utf-8"))
    require(codex_plugin.get("name") == "upaw" and codex_plugin.get("version") == VERSION and
            codex_plugin.get("skills") == "./skills/", "OpenAI plugin manifest metadata mismatch")
    codex_marketplace = strict_json(members[".agents/plugins/marketplace.json"].decode("utf-8"))
    codex_entries = codex_marketplace.get("plugins")
    require(codex_marketplace.get("name") == "upaw" and
            codex_marketplace.get("interface", {}).get("displayName") == "Universal Persistent Agent Workflow" and
            isinstance(codex_entries, list) and len(codex_entries) == 1,
            "Codex marketplace identity or plugin inventory mismatch")
    codex_entry = codex_entries[0]
    require(codex_entry.get("name") == "upaw" and codex_entry.get("source") == {
            "source": "url", "url": "https://github.com/Misty4119/upaw.git", "ref": "v" + VERSION} and
            codex_entry.get("policy") == {"installation": "AVAILABLE", "authentication": "ON_INSTALL"} and
            codex_entry.get("category") == "Productivity",
            "Codex marketplace must point at the pinned root plugin with the expected policy")
    claude_marketplace = strict_json(members[".claude-plugin/marketplace.json"].decode("utf-8"))
    claude_entries = claude_marketplace.get("plugins")
    require(claude_marketplace.get("name") == "upaw" and
            claude_marketplace.get("owner", {}).get("name") == "Misty4119" and
            isinstance(claude_entries, list) and len(claude_entries) == 1,
            "Claude marketplace must resolve the upaw plugin from the repository root")
    claude_entry = claude_entries[0]
    require(claude_entry.get("name") == "upaw" and claude_entry.get("source") == "./",
            "Claude marketplace must resolve the upaw plugin from the repository root")
    claude_plugin = strict_json(members[".claude-plugin/plugin.json"].decode("utf-8"))
    require(claude_plugin.get("name") == "upaw" and claude_plugin.get("version") == VERSION and
            claude_plugin.get("license") == "Apache-2.0" and
            claude_plugin.get("author", {}).get("name") == "Misty4119" and
            "skills" not in claude_plugin,
            "Claude plugin manifest metadata mismatch or duplicated default skill path")
    require("LICENSE" in members and "NOTICE" in members, "Public license or provenance notice missing")
    required = ("src/upaw/adaptation.py", "src/upaw/distribution.py", "src/upaw/durable.py", "src/upaw/portable.py",
                "assets/capability-snapshot.schema.json", "assets/experience.schema.json",
                "assets/experience-review.schema.json", "assets/strategy-decision.schema.json",
                "PORTABLE.en.md", "PORTABLE.zh-TW.md", "distributions/" + SINGLE_NAME,
                primary_path, "research/ecosystem_review.md",
                ".agents/plugins/marketplace.json", ".claude-plugin/plugin.json",
                ".claude-plugin/marketplace.json",
                ".github/workflows/ci.yml", ".github/workflows/release.yml")
    for rel in required:
        require(rel in members, f"Required v4.2 resource missing: {rel}")
    bundled_count = _bundle_parity(members)
    links = check_markdown_links(members)
    scan = check_text_safety(members)
    single = verify_archive(io.BytesIO(members["distributions/" + SINGLE_NAME]), single_skill=True)
    return {"ok": True, "version": VERSION, "manifest_files": count, "catalog_component_skills": len(skills),
            "unique_skill_names": len(names), "installable_skill_entries": len(public_skill_files) - 1,
            "bundled_skill_markdown_files": len(all_skill_files) - len(public_skill_files),
            "sample_files": len(list((ROOT / "samples").glob("*.json"))), "json_files": json_count,
            "bundled_resources": bundled_count, "local_markdown_links": links,
            "intensity_levels": len(TIERS), "patterns": len(PATTERNS), "domains": len(DOMAINS),
            "optional_runtime_schema": 1, "optional_adaptation_schema": 1,
            "single_skill": single, "text_scan": scan,
            "limits": "Structural/identity checks only; no native host activation or cross-model quality certification."}


if __name__ == "__main__":
    try:
        print(json.dumps(validate(), ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
