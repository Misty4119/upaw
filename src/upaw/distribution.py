"""Deterministic source and single-entry skill packaging; never an installer."""
from __future__ import annotations

import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import posixpath
import re
import stat
import tempfile
from urllib.parse import unquote, urlsplit
import zipfile

from .core import VERSION, WorkflowError, require

PACKAGE = "universal-persistent-agent-workflow"
COMPLETE_NAME = f"Universal-Persistent-Agent-Workflow-v{VERSION}-Complete.zip"
SINGLE_NAME = f"UPAW-v{VERSION}-Single-Skill.zip"
FIXED_TIME = (2026, 12, 4, 0, 0, 0)
IGNORED = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".hypothesis",
           ".git", ".upaw", ".upaw-local", ".superpowers", ".worktrees", ".agents", ".claude", ".codex", ".venv",
           "venv", "node_modules", "reports", "dist", "build"}
IGNORED_FILES = {"RELEASE-REPORT.zh-TW.md"}
BUNDLE_DIRS = ("skills", "references", "assets", "modes", "patterns", "profiles")
BUNDLE_FILES = ("PORTABLE.en.md", "PORTABLE.zh-TW.md", "LICENSE", "NOTICE")
TEXT_SUFFIXES = {".md", ".py", ".html", ".json", ".jsonl", ".toml", ".yaml", ".yml", ".txt", ".csv", ".in", ".xml", ".vtt"}
TEXT_FILENAMES = {"LICENSE", "NOTICE", ".gitignore", ".gitattributes", "CODEOWNERS"}
MAX_MEMBER_BYTES = 16 * 1024 * 1024
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
PLUGIN_IMAGE_FILES = {"plugin-assets/upaw-logo.png", "plugin-assets/upaw-logo-dark.png"}
SITE_IMAGE_FILES = {
    "site/assets/upaw-social-card.png",
    "site/assets/upaw-workflow-art.png",
    "site/assets/upaw-workflow-diagram.png",
    "site/assets/upaw-workflow-diagram.zh-TW.png",
    "site/assets/upaw-overview-poster.png",
}
PUBLISHABLE_VIDEO_FILES = {"site/assets/upaw-overview-15s.mp4"}
PUBLISHABLE_MEDIA_FILES = PLUGIN_IMAGE_FILES | SITE_IMAGE_FILES | PUBLISHABLE_VIDEO_FILES


def safe_relative(value):
    require(isinstance(value, str) and bool(value), "Package member path required")
    require("\\" not in value and ":" not in value and "\x00" not in value,
            "Noncanonical package path")
    p = PurePosixPath(value)
    require(not p.is_absolute() and not any(part in ("", ".", "..") for part in p.parts)
            and p.as_posix() == value, "Unsafe or noncanonical package path")
    return value


def no_symlink_chain(path):
    path = Path(path).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)), "Symlink path refused")
    return path.resolve()


def source_root():
    root = Path(__file__).resolve().parents[2]
    if (root / "PORTABLE.en.md").is_file():
        return root
    bundled = Path(__file__).resolve().parent / "bundled"
    require((bundled / "PORTABLE.en.md").is_file(), "Portable resources unavailable; use the complete ZIP")
    return bundled


def _ignored(path):
    # This exact path is repository-level Codex marketplace metadata, not a
    # local skill installation. Keep other .agents contents private.
    relative = path.as_posix()
    if relative == ".agents/plugins/marketplace.json":
        return False
    # Keep historical single-skill archives in Git for provenance, but include
    # only the current archive in a newly built Complete distribution.
    if _is_historical_single_skill_archive(path):
        return True
    if relative == "docs/superpowers/plans" or relative.startswith("docs/superpowers/plans/"):
        return True
    return (any(part in IGNORED or part.endswith(".egg-info") for part in path.parts)
            or path.suffix in (".pyc", ".pyo") or path.as_posix() == ".upaw-install.json"
            or path.as_posix() in IGNORED_FILES)


def _is_historical_single_skill_archive(path):
    return (path.parts[:1] == ("distributions",)
            and re.fullmatch(r"UPAW-v\d+\.\d+\.\d+-Single-Skill\.zip", path.name)
            and path.name != SINGLE_NAME)


def _is_text_path(path):
    return path.suffix in TEXT_SUFFIXES or path.name in TEXT_FILENAMES


def collect_source(root, *, allow_new_files=False):
    root = no_symlink_chain(root)
    require(root.is_dir(), "Package source directory required")
    manifest_path = root / "MANIFEST.json"
    allowed = None
    if manifest_path.is_file() and not allow_new_files:
        no_symlink_chain(manifest_path)
        manifest = strict_json(manifest_path.read_text(encoding="utf-8"))
        allowed = {name for name in _manifest_entries(manifest)
                   if not _ignored(PurePosixPath(name))}
    files = []
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if _ignored(rel):
            continue
        require(not path.is_symlink(), f"Symlink source member refused: {rel}")
        if path.is_dir():
            continue
        require(path.is_file(), f"Nonregular source member refused: {rel}")
        safe_relative(rel.as_posix())
        if rel.as_posix() == "MANIFEST.json":
            continue
        allowed_zip = rel.as_posix() == "distributions/" + SINGLE_NAME
        allowed_media = rel.as_posix() in PUBLISHABLE_MEDIA_FILES
        require(_is_text_path(path) or allowed_zip or allowed_media,
                f"Unexpected file type in source: {rel}")
        require(not path.name.startswith(".env") and path.suffix not in (".key", ".pem", ".p12"),
                f"Sensitive file type refused: {rel}")
        size = path.stat().st_size
        require(size <= MAX_MEMBER_BYTES, f"Package member too large: {rel}")
        prefix = path.read_bytes()[:4]
        require(not prefix.startswith((b"\x7fELF", b"MZ", b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf")),
                f"Native executable refused: {rel}")
        files.append(path)
    if allowed is not None:
        actual = {path.relative_to(root).as_posix() for path in files}
        require(actual == allowed,
                "Source inventory differs from MANIFEST.json; review the change and rebuild with --refresh-manifest")
    return files


def strict_json(text):
    def pairs(items):
        out = {}
        for key, value in items:
            require(key not in out, "Duplicate JSON key")
            out[key] = value
        return out
    def invalid_number(value):
        raise WorkflowError("Nonfinite JSON number: " + value)
    def finite_float(raw):
        value = float(raw)
        require(math.isfinite(value), "Nonfinite JSON number: " + raw)
        return value
    return json.loads(text, object_pairs_hook=pairs, parse_constant=invalid_number,
                      parse_float=finite_float)


def manifest_for(root, files):
    root = no_symlink_chain(root)
    return {"package": PACKAGE, "version": VERSION, "schema_version": 2,
            "optional_runtime_schema": 1, "optional_adaptation_schema": 1,
            "integrity_scope": "File identity only; not a signature, authority, or behavioral certificate.",
            "files": [{"path": path.relative_to(root).as_posix(),
                       "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size}
                      for path in sorted(files)]}


def _manifest_entries(manifest):
    require(isinstance(manifest, dict) and manifest.get("package") == PACKAGE
            and manifest.get("version") == VERSION, "Manifest package/version mismatch")
    entries = manifest.get("files")
    require(isinstance(entries, list) and bool(entries), "Manifest has no file inventory")
    expected = {}
    for entry in entries:
        require(isinstance(entry, dict) and set(entry) == {"path", "sha256", "bytes"}, "Invalid manifest entry")
        rel = safe_relative(entry["path"])
        require(rel != "MANIFEST.json" and rel not in expected, "Repeated or recursive manifest entry")
        require(isinstance(entry["sha256"], str) and re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]), "Invalid member digest")
        require(type(entry["bytes"]) is int and 0 <= entry["bytes"] <= MAX_MEMBER_BYTES, "Invalid member size")
        expected[rel] = entry
    return expected


def verify_manifest(root):
    root = no_symlink_chain(root)
    path = root / "MANIFEST.json"
    no_symlink_chain(path)
    require(path.is_file(), "Package manifest missing")
    expected = _manifest_entries(strict_json(path.read_text(encoding="utf-8")))
    actual = {p.relative_to(root).as_posix(): p for p in collect_source(root)}
    expected_paths = {rel for rel in expected if not _ignored(PurePosixPath(rel))}
    require(set(actual) == expected_paths, "Manifest inventory mismatch")
    for rel in expected_paths:
        entry = expected[rel]
        data = actual[rel].read_bytes()
        require(len(data) == entry["bytes"] and hashlib.sha256(data).hexdigest() == entry["sha256"],
                f"Manifest content mismatch: {rel}")
    return len(expected)


def _without_code(text):
    kept = []
    fence = None
    for line in text.splitlines():
        match = re.match(r"^\s*(`{3,}|~{3,})", line)
        if match:
            delimiter = match.group(1)
            if fence is None:
                fence = delimiter[0]
            elif delimiter[0] == fence:
                fence = None
            kept.append("")
        elif fence is None:
            kept.append(re.sub(r"(`+).*?\1", "", line))
        else:
            kept.append("")
    return "\n".join(kept)


def check_markdown_links(members):
    """Check concrete local Markdown targets, excluding fenced/inline examples."""
    checked = 0
    broken = []
    names = set(members)
    for rel, raw in members.items():
        if not rel.endswith(".md"):
            continue
        text = _without_code(raw.decode("utf-8"))
        links = re.findall(r"!?\[[^\]]*\]\(\s*(<[^>]+>|[^\s)]+)", text)
        links += re.findall(r"(?m)^\s{0,3}\[[^\]]+\]:\s*(<[^>]+>|\S+)", text)
        for link in links:
            link = link[1:-1] if link.startswith("<") and link.endswith(">") else link
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            path = unquote(parsed.path)
            if any(token in path for token in ("<", ">", "*", "{", "}")):
                continue  # Explicit schematic target, not a concrete file link.
            target = posixpath.normpath(posixpath.join(posixpath.dirname(rel), path))
            checked += 1
            if (target.startswith("../") or target.startswith("/") or target == ".."
                    or not (target in names or any(name.startswith(target.rstrip("/") + "/") for name in names))):
                broken.append({"file": rel, "target": link})
    require(not broken, "Broken local Markdown links: " + json.dumps(broken, ensure_ascii=False))
    return checked


def check_text_safety(members):
    patterns = [r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", r"\bAKIA[0-9A-Z]{16}\b",
                r"\bgh[pousr]_[A-Za-z0-9]{36,}\b", r"\bsk-[A-Za-z0-9]{32,}\b",
                r"/(?:home/agent|workspace/scratch|mnt/data)/[A-Za-z0-9_/.-]+"]
    for rel, content in members.items():
        if not _is_text_path(Path(rel)):
            continue
        text = content.decode("utf-8")
        require(not any(re.search(pattern, text) for pattern in patterns),
                f"Credential/private-workspace pattern found in {rel}")
    return {"scope": "Heuristic text scan only; not a secret-detection guarantee", "matched": 0}


def zip_bytes(members):
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, content in sorted(members.items()):
            safe_relative(name)
            require(isinstance(content, bytes), "ZIP payload must be bytes")
            info = zipfile.ZipInfo(name, date_time=FIXED_TIME)
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | 0o644) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    return data.getvalue()


def _strip_frontmatter(text):
    text = text.replace("\r\n", "\n")
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        require(end >= 0, "Incomplete portable frontmatter")
        text = text[end + 5:]
    return text.lstrip()


def single_skill_members(root):
    root = no_symlink_chain(root)
    required = root / "PORTABLE.en.md"
    no_symlink_chain(required)
    require(required.is_file(), "PORTABLE.en.md missing")
    body = _strip_frontmatter(required.read_text(encoding="utf-8"))
    license_path = root / "LICENSE"
    license_bytes = None
    if license_path.is_file():
        no_symlink_chain(license_path)
        license_bytes = license_path.read_bytes()
        require(len(license_bytes) <= MAX_MEMBER_BYTES, "License file too large")
        license_bytes.decode("utf-8")
    front = ("---\nname: " + PACKAGE + "\n"
             "description: Coordinate complex, uncertain or continuing agent work with proportionate planning, evidence, recovery and governed improvement. Use simple direct execution for small requests. Portable edition without a runtime.\n"
             + ("license: Apache-2.0\n" if license_bytes is not None else "") +
             "metadata:\n  version: \"" + VERSION + "\"\n---\n\n")
    members = {"SKILL.md": (front + body.rstrip() + "\n").encode("utf-8")}
    if license_bytes is not None:
        members["LICENSE"] = license_bytes
    notice_path = root / "NOTICE"
    if license_bytes is not None:
        require(notice_path.is_file(), "Apache-2.0 skill distribution requires NOTICE")
    if notice_path.is_file():
        no_symlink_chain(notice_path)
        notice_bytes = notice_path.read_bytes()
        require(len(notice_bytes) <= MAX_MEMBER_BYTES, "Notice file too large")
        notice_bytes.decode("utf-8")
        members["NOTICE"] = notice_bytes
    zh = root / "PORTABLE.zh-TW.md"
    no_symlink_chain(zh)
    require(zh.is_file(), "PORTABLE.zh-TW.md missing")
    members["PORTABLE.zh-TW.md"] = zh.read_bytes()
    for directory in ("references", "assets"):
        parent = root / directory
        no_symlink_chain(parent)
        require(parent.is_dir(), f"{directory} missing")
        for path in sorted(parent.rglob("*")):
            no_symlink_chain(path)
            relative = path.relative_to(root)
            if path.is_file() and path.suffix == ".md" and not _ignored(relative):
                rel = relative.as_posix()
                require(path.name != "SKILL.md", "Portable export must have exactly one skill entry")
                members[rel] = path.read_bytes()
    check_markdown_links(members)
    check_text_safety(members)
    return members


def single_skill_bytes(root):
    members = single_skill_members(root)
    return zip_bytes({PACKAGE + "/" + name: content for name, content in members.items()})


def write_new_file(output, data):
    output = no_symlink_chain(output)
    require(output.parent.is_dir(), "Output parent directory must exist")
    require(not output.exists(), "Output already exists; choose a new filename")
    # Exclusive creation prevents overwriting a path created between checking and opening.
    handle = output.open("xb")
    try:
        with handle:
            handle.write(data)
    except BaseException:
        output.unlink(missing_ok=True)
        raise
    return output


def atomic_generated_file(output, data):
    output = no_symlink_chain(output)
    require(output.parent.is_dir(), "Generated-file parent must exist")
    require(not output.exists() or output.is_file(), "Generated-file target must be regular")
    fd, temporary = tempfile.mkstemp(prefix=".upaw-packaging-", dir=output.parent)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
        os.replace(temporary, output)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def export_single_skill(output, *, source=None):
    root = source_root() if source is None else Path(source)
    output = no_symlink_chain(output)
    require(not output.exists(), "Output already exists; choose a new filename")
    require(not output.is_relative_to(root.absolute()), "Do not export inside the source package")
    data = single_skill_bytes(root)
    path = write_new_file(output, data)
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        count = len(archive.infolist())
    return {"ok": True, "path": str(path), "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data), "files": count, "skill_entries": 1,
            "installed": False, "runtime_included": False,
            "note": "Import/activation requires the target host's supported skill workflow."}


def verify_archive(archive, *, require_manifest=False, single_skill=False):
    with zipfile.ZipFile(archive) as zipf:
        infos = zipf.infolist()
        require(infos and len(infos) <= 5000, "Unexpected archive member count")
        require(sum(i.file_size for i in infos) <= MAX_ARCHIVE_BYTES, "Archive expands beyond the size budget")
        members = {}
        seen = set()
        for info in infos:
            safe_relative(info.filename)
            require(info.filename.startswith(PACKAGE + "/"), "Archive member outside canonical package root")
            rel = info.filename[len(PACKAGE) + 1:]
            safe_relative(rel)
            require(not _ignored(PurePosixPath(rel)), "Ignored local resource in archive")
            mode = info.external_attr >> 16
            require(stat.S_IFMT(mode) in (0, stat.S_IFREG) and not mode & 0o111,
                    "Symlink, nonregular or executable archive member refused")
            require(not info.flag_bits & 1 and not info.is_dir(), "Encrypted/directory archive member not expected")
            require(rel not in seen and info.file_size <= MAX_MEMBER_BYTES, "Duplicate or oversized archive member")
            seen.add(rel)
            require(_is_text_path(Path(rel)) or rel == "distributions/" + SINGLE_NAME
                    or rel in PUBLISHABLE_MEDIA_FILES,
                    "Unexpected archive file type")
        for info in infos:
            rel = info.filename[len(PACKAGE) + 1:]
            members[rel] = zipf.read(info)  # Also verifies each member CRC.
            require(not members[rel][:4].startswith((b"\x7fELF", b"MZ", b"\xcf\xfa\xed\xfe", b"\xfe\xed\xfa\xcf")),
                    "Native executable archive member refused")
    if require_manifest:
        require("MANIFEST.json" in members, "Archive manifest missing")
        expected = _manifest_entries(strict_json(members["MANIFEST.json"].decode("utf-8")))
        require(set(expected) == set(members) - {"MANIFEST.json"}, "Archive manifest inventory mismatch")
        for rel, entry in expected.items():
            require(len(members[rel]) == entry["bytes"] and hashlib.sha256(members[rel]).hexdigest() == entry["sha256"],
                    f"Archive content mismatch: {rel}")
    if single_skill:
        require([name for name in members if PurePosixPath(name).name == "SKILL.md"] == ["SKILL.md"],
                "Single-skill distribution must contain exactly one root SKILL.md")
        require(all(Path(name).suffix == ".md" or name in ("LICENSE", "NOTICE") for name in members),
                "Non-Markdown resource in single-skill distribution")
        require(not any(_ignored(PurePosixPath(name)) for name in members),
                "Ignored local resource in single-skill distribution")
        require("PORTABLE.zh-TW.md" in members, "Portable translation missing")
        root_skill = members["SKILL.md"].decode("utf-8")
        require(root_skill.startswith("---\n") and "\n---\n" in root_skill[4:], "Portable root frontmatter missing")
        front = root_skill.split("---", 2)[1]
        require(re.search(r"(?m)^name:\s*" + re.escape(PACKAGE) + r"\s*$", front), "Portable skill name mismatch")
        require(re.search(r"(?m)^  version:\s*[\"']?" + re.escape(VERSION) + r"[\"']?\s*$", front), "Portable skill version mismatch")
        if re.search(r"(?m)^license:\s*Apache-2\.0\s*$", front):
            require("LICENSE" in members, "Standalone skill license file missing")
            require("NOTICE" in members, "Standalone skill notice file missing")
    return {"ok": True, "files": len(members), "markdown_links": check_markdown_links(members),
            "text_scan": check_text_safety(members)}
