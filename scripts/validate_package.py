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
from html.parser import HTMLParser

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


class _SiteInventory(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = False
        self.description = False
        self.logo_sources = set()
        self.accessible_images = set()
        self.meta = {}

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_data(self, data):
        if data.strip() and self._tag == "title":
            self.title = True

    def handle_starttag(self, tag, attrs):
        self._tag = tag
        values = dict(attrs)
        if tag == "meta":
            key = values.get("property") or values.get("name")
            if key:
                self.meta[key.lower()] = values.get("content", "")
        if tag == "meta" and values.get("name", "").lower() == "description":
            self.description = bool(values.get("content", "").strip())
        if tag == "img":
            source = values.get("src", "")
            if source in {"assets/upaw-logo.png", "assets/upaw-logo-dark.png"}:
                self.logo_sources.add(source)
            elif source.startswith("assets/") and values.get("alt", "").strip():
                self.accessible_images.add(source)
        if tag == "source":
            source = values.get("srcset", "").split(",", 1)[0].strip().split(" ", 1)[0]
            if source.startswith("assets/"):
                self.logo_sources.add(source)


def _validate_discovery_assets(members):
    gemini = strict_json(members["gemini-extension.json"].decode("utf-8"))
    require(gemini.get("name") == "upaw" and gemini.get("version") == VERSION and
            bool(gemini.get("description")), "Gemini CLI extension manifest must match the package version")

    config = strict_json(members["skills.sh.json"].decode("utf-8"))
    require(isinstance(config, dict) and
            config.get("$schema") == "https://skills.sh/schemas/skills.sh.schema.json" and
            config.get("notGrouped") == "bottom" and isinstance(config.get("groupings"), list),
            "Invalid skills.sh grouping configuration")
    grouped = []
    for grouping in config["groupings"]:
        require(isinstance(grouping, dict) and isinstance(grouping.get("title"), str) and
                grouping["title"].strip() and isinstance(grouping.get("skills"), list) and
                bool(grouping["skills"]), "Invalid skills.sh grouping entry")
        grouped.extend(grouping["skills"])
    expected = {Path(entry["path"]).parent.name for entry in catalog()["skills"]}
    expected.add(PACKAGE)
    require(len(grouped) == len(set(grouped)) and set(grouped) == expected,
            "skills.sh groupings must cover each installable skill exactly once")

    page = members["site/index.html"].decode("utf-8")
    parser = _SiteInventory()
    parser.feed(page)
    require("<html lang=\"en\">" in page and "<title>" in page and parser.title and
            parser.description, "Website must declare English language, title and description")
    require(f"tree/v{VERSION}/skills/{PACKAGE}" in page and f"UPAW v{VERSION}" in page,
            "Website install links and version label must match the current package version")
    require("https://skills.sh/Misty4119/upaw" in page,
            "Website must link to UPAW's live community skills directory listing")
    require("gemini skills install https://github.com/Misty4119/upaw --path skills/universal-persistent-agent-workflow --scope user" in page,
            "Website must include the Gemini CLI native skill install command")
    require(f"universal-persistent-agent-workflow@v{VERSION}" in page,
            "Website must include a version-pinned GitHub Copilot CLI skill install command")
    require("vscode.dev/redirect?url=vscode%3A%2F%2Fchat-plugin%2Finstall" in page and
            f"%2523v{VERSION}" in page,
            "Website must include a version-pinned VS Code plugin install link")
    require('class="skip-link"' in page and 'href="#main-content"' in page and
            'id="main-content"' in page and "a:focus-visible" in page,
            "Website must provide keyboard skip navigation and visible focus styles")
    require('media="(prefers-color-scheme: dark)"' in page and
            'meta property="og:url"' in page and 'rel="canonical"' in page,
            "Website must declare its canonical URL and light/dark browser theme colors")
    require(parser.meta.get("og:image") == "https://misty4119.github.io/upaw/assets/upaw-social-card.png" and
            parser.meta.get("twitter:image") == parser.meta.get("og:image") and
            parser.meta.get("twitter:card") == "summary_large_image" and
            parser.meta.get("og:image:width") == "1280" and parser.meta.get("og:image:height") == "640",
            "Website must advertise a standard-size social preview image")
    social_image = members.get("site/assets/upaw-social-card.png", b"")
    require(social_image.startswith(b"\x89PNG\r\n\x1a\n") and
            int.from_bytes(social_image[16:20], "big") == 1280 and
            int.from_bytes(social_image[20:24], "big") == 640 and
            len(social_image) < 1024 * 1024,
            "Social preview image must be a valid sub-1-MiB 1280x640 PNG")
    media_assets = {
        "site/assets/upaw-workflow-art.png": (1672, 941),
        "site/assets/upaw-workflow-diagram.png": (1280, 640),
        "site/assets/upaw-workflow-diagram.zh-TW.png": (1280, 640),
        "site/assets/upaw-overview-poster.png": (1280, 720),
    }
    for name, (width, height) in media_assets.items():
        image = members.get(name, b"")
        require(image.startswith(b"\x89PNG\r\n\x1a\n") and
                int.from_bytes(image[16:20], "big") == width and
                int.from_bytes(image[20:24], "big") == height,
                f"Promotion image must be a valid {width}x{height} PNG: {name}")
    video = members.get("site/assets/upaw-overview-15s.mp4", b"")
    require(len(video) < 2 * 1024 * 1024 and len(video) >= 12 and video[4:8] == b"ftyp",
            "Workflow overview must be a compact MP4 file")
    require("assets/upaw-workflow-art.png" in page and
            'id="overview"' in page and
            "assets/upaw-overview-15s.mp4" in page and
            "assets/upaw-overview.en.vtt" in page and
            "assets/upaw-overview.zh-TW.vtt" in page,
            "Website must include the overview artwork, video, and both subtitle tracks")
    for name in ("site/assets/upaw-overview.en.vtt", "site/assets/upaw-overview.zh-TW.vtt"):
        subtitles = members.get(name, b"").decode("utf-8")
        require(subtitles.startswith("WEBVTT\n") and subtitles.count(" --> ") == 5,
                f"Overview subtitle track must contain five cues: {name}")
    require('width="1254" height="1254"' in page,
            "Website logo images must declare intrinsic dimensions")
    require({"assets/upaw-logo.png", "assets/upaw-logo-dark.png"}.issubset(parser.logo_sources),
            "Website must include accessible light and dark UPAW logos")
    require("assets/upaw-workflow-art.png" in parser.accessible_images,
            "Website hero artwork must include alternative text")
    require("google-analytics" not in page.lower() and "googletagmanager" not in page.lower() and
            "plausible.io" not in page.lower(), "Website must not include analytics trackers")


def validate():
    count = verify_manifest(ROOT)
    members = {path.relative_to(ROOT).as_posix(): path.read_bytes() for path in collect_source(ROOT)}
    _validate_discovery_assets(members)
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
                ".github/workflows/ci.yml", ".github/workflows/release.yml",
                ".github/workflows/pages.yml", "site/index.html", "site/robots.txt", "site/sitemap.xml",
                "skills.sh.json", "research/distribution_ecosystem_review_2026-12-04.md")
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
