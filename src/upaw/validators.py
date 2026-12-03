"""Narrow deterministic validators. Passing these never proves broader real-world correctness."""
import json
import re
from .core import WorkflowError, safe_local, file_digest


def _pointer(document, pointer):
    if pointer == "":
        return document
    if not isinstance(pointer, str) or not pointer.startswith("/"):
        raise WorkflowError("JSON pointer must start with /")
    current = document
    for segment in pointer[1:].split("/"):
        if re.search(r"~(?:[^01]|$)", segment):
            raise WorkflowError("Invalid JSON pointer escape")
        segment = segment.replace("~1", "/").replace("~0", "~")
        if isinstance(current, list):
            if not re.fullmatch(r"0|[1-9][0-9]*", segment):
                raise WorkflowError("Invalid JSON pointer array index")
            current = current[int(segment)]
        elif isinstance(current, dict):
            current = current[segment]
        else:
            raise WorkflowError("Invalid JSON pointer traversal")
    return current


def validate(root, artifact, rule):
    if artifact["kind"] != "local":
        return {"ok": False, "reason": "Only local artifacts are machine validated by this release"}
    try:
        p = safe_local(root, artifact["path"])
        sha, size = file_digest(p)
        if sha != artifact["sha256"] or size != artifact["size_bytes"]:
            return {"ok": False, "reason": "Registered artifact digest changed"}
        if not isinstance(rule, dict):
            return {"ok": False, "reason": "Missing deterministic validation rule"}
        kind = rule.get("kind")
        if kind == "sha256_equals":
            expected = rule.get("expected")
            return {"ok": sha == expected, "reason": "sha256_equals", "actual": sha}
        if kind == "size_range":
            minimum, maximum = rule.get("min_bytes", 0), rule.get("max_bytes", 2**63 - 1)
            if type(minimum) is not int or type(maximum) is not int or minimum < 0 or maximum < minimum:
                return {"ok": False, "reason": "Invalid size_range rule"}
            return {"ok": minimum <= size <= maximum, "reason": "size_range", "actual": size}
        if kind == "text_contains":
            needle = rule.get("needle")
            if not isinstance(needle, str) or not needle or len(needle) > 10000 or size > 2 * 1024 * 1024:
                return {"ok": False, "reason": "Invalid text_contains rule or file too large"}
            return {"ok": needle in p.read_text(encoding="utf-8"), "reason": "text_contains"}
        if kind == "json_pointer_equals":
            if size > 2 * 1024 * 1024 or "expected" not in rule:
                return {"ok": False, "reason": "Invalid json_pointer_equals rule or file too large"}
            actual = _pointer(json.loads(p.read_text(encoding="utf-8")), rule.get("pointer", ""))
            return {"ok": type(actual) is type(rule["expected"]) and actual == rule["expected"], "reason": "json_pointer_equals"}
        return {"ok": False, "reason": "Unsupported validator kind"}
    except (OSError, UnicodeError, ValueError, KeyError, IndexError, TypeError, WorkflowError, json.JSONDecodeError) as exc:
        return {"ok": False, "reason": f"Validation error: {type(exc).__name__}"}
