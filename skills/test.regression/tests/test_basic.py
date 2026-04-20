#!/usr/bin/env python3
"""Basic tests for test.regression skill."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _extract_failed_tests

REPORT_WITH_FAILURES = {
    "timestamp": "2026-07-01T10:00:00",
    "pipeline_success": False,
    "results": {
        "stage7_testing": {
            "unit": {
                "output": "FAILED tests/test_api.py::test_health_check\nFAILED tests/test_api.py::test_get_users\n2 failed"
            }
        }
    }
}

REPORT_NO_FAILURES = {
    "timestamp": "2026-07-01T10:00:00",
    "pipeline_success": True,
    "results": {
        "stage7_testing": {
            "unit": {"output": "5 passed"}
        }
    }
}


def test_extract_failures():
    failed = _extract_failed_tests(REPORT_WITH_FAILURES)
    assert len(failed) == 2
    assert "tests/test_api.py::test_health_check" in failed
    print(f"[OK] extracted {len(failed)} failures")


def test_generates_regression_tests():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(
            json.dumps(REPORT_WITH_FAILURES), encoding="utf-8"
        )
        # Create minimal main.py
        backend = p / "code" / "backend"
        backend.mkdir(parents=True)
        (backend / "main.py").write_text(
            'from fastapi import FastAPI\napp = FastAPI()\n@app.get("/health")\ndef health(): return {"status": "healthy"}\n',
            encoding="utf-8"
        )
        report = run(p)
        assert report["gate_pass"]
        assert report["tests_generated"] == 2
        assert (p / "tests" / "test_regression.py").exists()
        print(f"[OK] generated {report['tests_generated']} regression tests")


def test_no_failures_skips():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(
            json.dumps(REPORT_NO_FAILURES), encoding="utf-8"
        )
        report = run(p)
        assert report["gate_pass"]
        assert report["tests_generated"] == 0
        print("[OK] no failures = no regression tests needed")


if __name__ == "__main__":
    test_extract_failures()
    test_generates_regression_tests()
    test_no_failures_skips()
    print("ALL TESTS PASSED")
