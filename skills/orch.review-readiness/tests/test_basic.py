#!/usr/bin/env python3
"""Basic test for orch.review-readiness skill."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run


def test_all_clear():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.prd.report.json").write_text(
            json.dumps({"score": 90, "health": "GREEN", "timestamp": "2026-07-01T10:00:00"}),
            encoding="utf-8"
        )
        (p / "design.plan-review.json").write_text(
            json.dumps({"gate_pass": True, "score": 8.0, "total_issues": 0, "timestamp": "2026-07-01T10:01:00"}),
            encoding="utf-8"
        )
        (p / "pipeline-report.json").write_text(
            json.dumps({"pipeline_success": True, "scores": {"coverage": 97}, "timestamp": "2026-07-01T10:05:00"}),
            encoding="utf-8"
        )
        r = run(p)
        assert r["gate_pass"], "Expected gate_pass=True"
        print(f"[OK] all clear: {r['verdict']}")


def test_prd_fail():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.prd.report.json").write_text(
            json.dumps({"score": 50, "health": "RED", "timestamp": "2026-07-01T10:00:00"}),
            encoding="utf-8"
        )
        r = run(p)
        assert not r["gate_pass"], "Expected gate_pass=False when PRD score < 80"
        print(f"[OK] PRD fail detected: {r['verdict']}")


if __name__ == "__main__":
    test_all_clear()
    test_prd_fail()
    print("ALL TESTS PASSED")
