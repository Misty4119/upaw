#!/usr/bin/env python3
"""Deterministic regression fixture evaluator (NOT live agent/provider testing)."""
import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from upaw.routing import choose


def main():
    cases=json.loads((ROOT/'evals/v4_route_cases.json').read_text())['cases']
    failures=[]
    for case in cases:
        try:
            actual=choose(case['signals']).as_dict()
            mismatch={k:{'expected':v,'actual':actual.get(k)} for k,v in case['expect'].items() if actual.get(k)!=v}
            if mismatch:failures.append({'id':case['id'],'mismatch':mismatch})
        except Exception as exc:
            failures.append({'id':case['id'],'exception':str(exc)})
    print(json.dumps({'ok':not failures,'fixture_cases':len(cases),'passed':len(cases)-len(failures),
                      'failed':len(failures),'failures':failures,
                      'scope':'Deterministic router regression fixtures only; not external agent quality or safety.'},indent=2))
    return 0 if not failures else 1

if __name__=='__main__': raise SystemExit(main())
