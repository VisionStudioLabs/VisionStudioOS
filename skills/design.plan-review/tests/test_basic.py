#!/usr/bin/env python3
"""Basic test for design.plan-review skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run

PRD_GOOD = """
# My Platform

## Purpose
Solve real user pain with measurable outcomes.

## Requirements
- [ ] User authentication (JWT)
- [ ] Dashboard with loading, empty, error, success, disabled states
- [ ] Mobile-responsive layout (breakpoints: 640/768/1024px)
- [ ] WCAG 2.2 AA accessibility, aria labels, keyboard navigation

## User Stories
As a user I want to see my dashboard so that I can track progress.
Entry: login -> core: dashboard -> exit: logout

## Design System
Uses design tokens (CSS vars --color-primary), Button/Card/Input components.
Color palette: OKLCH-based, spacing scale 4pt grid.

## Success Criteria
- API p99 < 50ms, 99.9% uptime, coverage >= 95%
"""

PRD_SLOP = """
# My App

## Purpose
A clean modern UI with beautiful gradient hero section.

## Requirements
- [ ] Nice looking interface
- [ ] 3-column icon grid layout
- [ ] Glassmorphism cards
"""


def test_good_prd():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.spec.md").write_text(PRD_GOOD, encoding="utf-8")
        r = run(p)
        assert r["score"] >= 5, f"Expected score >= 5, got {r['score']}"
        print(f"[OK] good PRD score: {r['score']}/10")


def test_slop_detected():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.spec.md").write_text(PRD_SLOP, encoding="utf-8")
        r = run(p)
        slop_score = r["passes"]["ai-slop"]["score"]
        assert slop_score < 8, f"Expected slop score < 8, got {slop_score}"
        print(f"[OK] slop detected, ai-slop score: {slop_score}/10")


def test_missing_prd():
    with tempfile.TemporaryDirectory() as d:
        r = run(Path(d))
        assert not r["gate_pass"]
        print("[OK] missing PRD returns gate_pass=False")


if __name__ == "__main__":
    test_good_prd()
    test_slop_detected()
    test_missing_prd()
    print("ALL TESTS PASSED")
