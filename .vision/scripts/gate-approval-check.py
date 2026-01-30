#!/usr/bin/env python3
import json
import os
import sys
from glob import glob

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RUNS_DIR = os.path.join(ROOT, ".vision", "runs")

FAIL_RISKS = {"high", "critical"}

def load_json(path: str):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None

def main():
    paths = sorted(glob(os.path.join(RUNS_DIR, "*", "*.json")))
    if not paths:
        print("OK: no run artifacts found")
        return 0

    bad = []
    checked = 0

    for p in paths:
        doc = load_json(p)
        if not isinstance(doc, dict):
            continue
        checked += 1

        meta = doc.get("meta") or {}
        if not isinstance(meta, dict):
            meta = {}

        risk = (meta.get("risk") or "").strip().lower()
        approval_ref = meta.get("approval_ref")

        if risk in FAIL_RISKS:
            if not approval_ref:
                bad.append((p, risk, "missing approval_ref", None))
                continue

            # allow relative approval refs
            ref = approval_ref
            if isinstance(ref, str):
                if not os.path.isabs(ref):
                    ref = os.path.abspath(os.path.join(ROOT, ref))
                if not os.path.exists(ref):
                    bad.append((p, risk, "approval_ref not found", ref))

    if bad:
        print("❌ Gate fail: high/critical runs without valid approval_ref")
        for (run_file, risk, reason, ref) in bad[:50]:
            print(f"- run: {run_file}")
            print(f"  risk: {risk}")
            print(f"  reason: {reason}")
            if ref:
                print(f"  approval_ref: {ref}")
        print(f"Summary: checked={checked}, violations={len(bad)}")
        return 2

    print(f"OK: approval enforcement passed (checked={checked})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
