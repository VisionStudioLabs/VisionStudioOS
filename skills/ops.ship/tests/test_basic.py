#!/usr/bin/env python3
"""Basic tests for ops.ship skill."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run

PIPE_PASS = {"pipeline_success": True, "scores": {"coverage": 97, "security": 100}}
PIPE_FAIL = {"pipeline_success": False, "scores": {"coverage": 60, "security": 80}}
PIPE_WARN = {"pipeline_success": True, "scores": {"coverage": 85, "security": 100}}


def test_ready_to_ship():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(json.dumps(PIPE_PASS), encoding="utf-8")
        r = run(p)
        assert r["gate_pass"], f"Expected pass: {r}"
        assert "READY" in r["verdict"]
        print(f"[OK] ready: {r['verdict']}")


def test_blocked_pipeline():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(json.dumps(PIPE_FAIL), encoding="utf-8")
        r = run(p)
        assert not r["gate_pass"]
        assert r["blockers"]
        print(f"[OK] blocked: {r['blockers'][0][:50]}")


def test_warn_coverage():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(json.dumps(PIPE_WARN), encoding="utf-8")
        r = run(p)
        assert r["gate_pass"]  # warn does not block
        assert "WARN" in r["verdict"]
        print(f"[OK] warn: {r['verdict']}")


if __name__ == "__main__":
    test_ready_to_ship()
    test_blocked_pipeline()
    test_warn_coverage()
    print("ALL TESTS PASSED")
