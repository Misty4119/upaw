#!/usr/bin/env python3
"""Run deterministic v4.2 contract fixtures; never claim live model evaluation."""
from datetime import datetime
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from upaw.orchestration import plan
from upaw.evaluation import evaluate


def main():
    fixtures = json.loads((ROOT / "evals/v42_orchestration_cases.json").read_text(encoding="utf-8"))
    clock = datetime.fromisoformat(fixtures["as_of"].replace("Z", "+00:00"))
    failures = []
    for case in fixtures["cases"]:
        result = plan(case["input"], current_time=clock)
        mismatch = {key: {"expected": value, "actual": result.get(key)}
                    for key, value in case["expect"].items() if result.get(key) != value}
        if mismatch:
            failures.append({"id": case["id"], "mismatch": mismatch})
    result = evaluate(json.loads((ROOT / "samples/v42-evaluation-synthetic.json").read_text(encoding="utf-8")))
    if result["recommendation"] != "do-not-adopt-from-this-record" or result["adoption_performed"]:
        failures.append({"id": "synthetic-evaluation", "error": "Synthetic records must not authorize adoption"})
    n = len(fixtures["cases"]) + 1
    print(json.dumps({"ok": not failures, "fixture_cases": n, "passed": n - len(failures),
                      "failed": len(failures), "failures": failures,
                      "scope": "Deterministic local contract fixtures only. No model, auto-trigger or provider execution."}, indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
