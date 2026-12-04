#!/usr/bin/env python3
"""Build a minimal, root-layout ZIP for the OpenAI Agent Plugin directory."""
import argparse
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import struct
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from upaw.core import VERSION, WorkflowError, require
from upaw.distribution import (MAX_MEMBER_BYTES, PLUGIN_IMAGE_FILES, check_markdown_links,
    check_text_safety, collect_source, no_symlink_chain, safe_relative, strict_json,
    write_new_file, zip_bytes)

OUTPUT_NAME = f"UPAW-v{VERSION}-OpenAI-Plugin.zip"
REQUIRED_FILES = {
    "plugin.json", "LICENSE", "NOTICE", "PRIVACY.md", "TERMS.md",
    *PLUGIN_IMAGE_FILES,
}
SUPPORTED_CATEGORIES = {
    "Business & Operations", "Communication", "Creativity", "Data & Analytics",
    "Developer Tools", "Education & Research", "Entertainment", "Finance",
    "Healthcare", "Other", "Productivity", "Scientific Research", "Security", "Travel",
}


def _hex_rgb(value):
    require(isinstance(value, str) and len(value) == 7 and value.startswith("#"),
            "Brand colors must use #RRGGBB")
    try:
        return tuple(int(value[index:index + 2], 16) for index in (1, 3, 5))
    except ValueError as exc:
        raise WorkflowError("Brand color is not hexadecimal") from exc


def _luminance(value):
    channels = []
    for channel in _hex_rgb(value):
        encoded = channel / 255
        channels.append(encoded / 12.92 if encoded <= 0.04045 else ((encoded + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast(a, b):
    light, dark = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def _check_icon(data, name, minimum):
    require(len(data) <= 5 * 1024 * 1024, f"Plugin icon exceeds 5 MiB: {name}")
    require(data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) >= 24,
            f"Plugin icon must be a valid PNG: {name}")
    width, height = struct.unpack(">II", data[16:24])
    require(width == height and width >= minimum, f"Plugin icon dimensions are too small or not square: {name}")


def _source_members(root):
    root = no_symlink_chain(root)
    files = collect_source(root)
    source = {path.relative_to(root).as_posix(): path.read_bytes() for path in files}
    require(REQUIRED_FILES <= set(source), "Plugin package is missing a license, privacy/terms, or icon file")
    skill_paths = {name for name in source if name.startswith("skills/")}
    skill_entries = {name for name in skill_paths if name.endswith("/SKILL.md")}
    require(len(skill_entries) == 27, "OpenAI plugin must contain exactly 27 installable skills")
    required = REQUIRED_FILES | skill_paths
    members = {name: source[name] for name in required}
    require(set(members) == required, "Could not resolve the complete plugin member inventory")

    manifest = strict_json(members["plugin.json"].decode("utf-8"))
    require(manifest.get("name") == "upaw" and manifest.get("version") == VERSION
            and manifest.get("license") == "Apache-2.0", "Plugin identity, version, or license mismatch")
    openai = manifest.get("extensions", {}).get("com.openai")
    require(isinstance(openai, dict), "OpenAI extension metadata missing")
    interface = openai.get("interface")
    require(isinstance(interface, dict), "OpenAI listing interface metadata missing")
    required_text = ("displayName", "shortDescription", "longDescription", "developerName", "category",
                     "websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL")
    require(all(isinstance(interface.get(field), str) and interface[field].strip() for field in required_text),
            "OpenAI listing is missing required text or URL metadata")
    require(len(interface["displayName"]) <= 30 and len(interface["shortDescription"]) <= 30
            and len(interface["longDescription"]) <= 4000 and len(interface["developerName"]) <= 80,
            "OpenAI listing text exceeds a submission limit")
    require(interface["category"] in SUPPORTED_CATEGORIES, "Unsupported OpenAI plugin category")
    for field in ("websiteURL", "supportURL", "privacyPolicyURL", "termsOfServiceURL"):
        from urllib.parse import urlsplit
        parsed = urlsplit(interface[field])
        require(parsed.scheme == "https" and bool(parsed.netloc), f"OpenAI listing URL must use HTTPS: {field}")
    capabilities = interface.get("capabilities")
    require(isinstance(capabilities, list) and 1 <= len(capabilities) <= 20
            and all(isinstance(value, str) and value.strip() and len(value) <= 120 for value in capabilities),
            "OpenAI capability labels are missing or invalid")
    default_prompts = interface.get("defaultPrompt", [])
    require(isinstance(default_prompts, list) and len(default_prompts) <= 3
            and all(isinstance(value, str) and value.strip() and "\n" not in value and len(value) <= 128
                    for value in default_prompts),
            "OpenAI default prompts are invalid")
    for field, minimum in (("logo", 256), ("composerIcon", 48),
                           ("logoDark", 256), ("composerIconDark", 48)):
        relative = interface.get(field)
        require(isinstance(relative, str) and relative.startswith("./plugin-assets/"),
                f"OpenAI icon path must be package-relative: {field}")
        name = safe_relative(relative[2:])
        require(name in PLUGIN_IMAGE_FILES and name in members, f"OpenAI icon file is not packaged: {field}")
        _check_icon(members[name], name, minimum)
    require(_contrast(interface.get("brandColor"), "#FFFFFF") >= 2,
            "OpenAI light-theme brand color needs at least 2:1 contrast against white")
    require(_contrast(interface.get("brandColorDark"), "#212121") >= 2,
            "OpenAI dark-theme brand color needs at least 2:1 contrast against #212121")

    review = openai.get("review", {})
    require(review.get("commerce") is False and bool(review.get("commerce_description")),
            "OpenAI commerce declaration must explicitly state that commerce is disabled")
    prompts = review.get("prompts", [])
    require(isinstance(prompts, list) and 2 <= len(prompts) <= 20
            and all(isinstance(prompt, str) and prompt.strip() and len(prompt) <= 4000 for prompt in prompts),
            "OpenAI review prompts are missing or invalid")
    require("mcp.json" not in members and not openai.get("apps"),
            "Skills-only plugin archive must not declare an MCP server or app mapping")
    publication = openai.get("publication", {})
    require(publication.get("countries") == [] and bool(publication.get("release_notes")),
            "OpenAI publication metadata must explicitly define all-country targeting and release notes")
    translation = publication.get("translations", {}).get("zh-TW", {})
    require(isinstance(translation.get("subtitle"), str) and len(translation["subtitle"]) <= 30
            and isinstance(translation.get("description"), str)
            and len(translation["description"]) <= 4000,
            "OpenAI Traditional Chinese listing translation is missing or too long")
    check_markdown_links(members)
    check_text_safety(members)
    return members


def build(output=None, *, root=ROOT):
    root = no_symlink_chain(root)
    output = no_symlink_chain(output or (root.parent / OUTPUT_NAME))
    require(not output.is_relative_to(root), "OpenAI plugin ZIP output must be outside the source tree")
    require(output.parent.is_dir(), "Output parent directory must exist")
    require(not output.exists(), "Output ZIP already exists; choose a new path")
    members = _source_members(root)
    data = zip_bytes(members)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(archive.testzip() is None, "OpenAI plugin ZIP failed its CRC check")
        names = archive.namelist()
        require(len(names) == len(set(names)) and "plugin.json" in names,
                "OpenAI plugin ZIP has duplicate paths or no root manifest")
        require(all(PurePosixPath(name).parts[0] != "universal-persistent-agent-workflow" for name in names),
                "OpenAI plugin ZIP must place plugin.json at the archive root")
        for name in names:
            safe_relative(name)
    write_new_file(output, data)
    return {"ok": True, "path": str(output), "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data), "files": len(members), "skills": 27,
            "contains_runtime": False, "contains_mcp": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help=f"New ZIP path; default {OUTPUT_NAME} beside source")
    args = parser.parse_args()
    try:
        print(json.dumps(build(args.output), ensure_ascii=False, indent=2))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        raise SystemExit(1)
