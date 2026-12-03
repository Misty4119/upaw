"""Static skill registry and safe (non-executing) dependency resolution."""
import json
from pathlib import Path
from .core import VERSION, WorkflowError, require, file_digest


def package_root():
    unpacked = Path(__file__).resolve().parents[2]
    if (unpacked / "skills" / "catalog.json").is_file():
        return unpacked
    installed = Path(__file__).resolve().parent / "bundled"
    require((installed / "skills" / "catalog.json").is_file(), "Bundled skill catalog missing")
    return installed


def catalog():
    root = package_root()
    data = json.loads((root / "skills" / "catalog.json").read_text(encoding="utf-8"))
    require(data.get("catalog_version") == VERSION, "Unsupported skill catalog version")
    entries = data.get("skills", [])
    ids = [e["id"] for e in entries]
    require(len(ids) == len(set(ids)), "Duplicate skill IDs")
    for e in entries:
        path = (root / e["path"]).resolve()
        require(path.is_relative_to((root / "skills").resolve()) and path.is_file(), f"Missing or unsafe skill file: {e['id']}")
        require(path.name == "SKILL.md", f"Skill must point at SKILL.md: {e['id']}")
        require(e["layer"] in ("S0", "S1", "S2", "S3", "S4", "S5", "S6"), f"Invalid layer: {e['id']}")
        require(all(d in ids for d in e.get("requires", [])), f"Unresolved dependency: {e['id']}")
    return data


def resolve(tags):
    data = catalog()["skills"]
    entries = {e["id"]: e for e in data}
    chosen = {e["id"] for e in data if e["layer"] == "S0" or (tags and set(tags) & set(e.get("tags", [])))}
    visiting = set()
    visited = set()
    result = []
    def visit(key):
        if key in visiting:
            raise WorkflowError(f"Circular skill dependencies: {key}")
        if key in visited:
            return
        visiting.add(key)
        for d in entries[key].get("requires", []):
            visit(d)
        visiting.remove(key)
        visited.add(key)
        result.append(entries[key])
    for key in sorted(chosen):
        visit(key)
    return {"ok": True, "tags": tags, "skills": [{"id": e["id"], "layer": e["layer"], "path": e["path"]} for e in result], "note": "Resolution returns file paths only; it never executes skills or grants authority"}
