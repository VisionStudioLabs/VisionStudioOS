#!/usr/bin/env python3
"""Basic tests for test.qa-report skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _classify_issues, _health_score


def test_always_gate_pass():
    """QA report never blocks -- always gate_pass=True."""
    with tempfile.TemporaryDirectory() as d:
        r = run(Path(d))
        assert r["gate_pass"], "QA report should always pass (report-only)"
        print("[OK] gate_pass=True always")


def test_health_score_all_ok():
    results = [{"ok": True}, {"ok": True}, {"ok": True}]
    issues = []
    score = _health_score(results, issues)
    assert score == 100, f"Expected 100, got {score}"
    print(f"[OK] all ok -> health_score=100")


def test_health_score_with_critical():
    results = [{"ok": False}, {"ok": True}, {"ok": True}]
    issues = [{"severity": "CRITICAL"}]
    score = _health_score(results, issues)
    assert score < 80, f"Expected < 80, got {score}"
    print(f"[OK] critical issue -> health_score={score}")


def test_classify_500():
    results = [{"method": "GET", "path": "/health", "status": 500, "ok": False}]
    issues = _classify_issues(results)
    assert any(i["severity"] == "CRITICAL" for i in issues)
    print("[OK] 500 -> CRITICAL issue")


def test_classify_404():
    results = [{"method": "GET", "path": "/users", "status": 404, "ok": False}]
    issues = _classify_issues(results)
    assert any(i["severity"] == "HIGH" for i in issues)
    print("[OK] 404 -> HIGH issue")


def test_no_code_returns_report():
    with tempfile.TemporaryDirectory() as d:
        r = run(Path(d))
        assert r["gate_pass"]
        assert r["health_score"] == 0
        assert r.get("note")
        print(f"[OK] no code -> health_score=0, note present")


if __name__ == "__main__":
    test_always_gate_pass()
    test_health_score_all_ok()
    test_health_score_with_critical()
    test_classify_500()
    test_classify_404()
    test_no_code_returns_report()
    print("ALL TESTS PASSED")
