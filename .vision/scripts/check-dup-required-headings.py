#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path
from collections import Counter

REQUIRED = [
    "## Feature Meta",
    "## Problem / Why now",
    "## Users & Journey",
    "## Scope",
    "## User Stories",
    "## Acceptance Criteria",
    "## Non-Functional Requirements",
    "## Dependencies / Risks",
    "## Rollout Plan",
    "## Observability",
    "## Test Plan",
]

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: check-dup-required-headings.py <feature.spec.md>", file=sys.stderr)
        return 2

    p = Path(sys.argv[1])
    if not p.exists():
        print(f"❌ Missing file: {p}", file=sys.stderr)
        return 2

    text = p.read_text(encoding="utf-8", errors="ignore")
    lines = [ln.rstrip("\n") for ln in text.splitlines()]

    counts = Counter(ln.strip() for ln in lines if ln.startswith("## "))
    dup = [(h, counts[h]) for h in REQUIRED if counts[h] > 1]

    if dup:
        print("❌ Duplicate required headings found:")
        for h, n in dup:
            print(f" - {h} x{n}")
        print("Fix: keep only ONE canonical block (dedupe), then re-run.")
        return 1

    print("OK: no duplicate required headings")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
