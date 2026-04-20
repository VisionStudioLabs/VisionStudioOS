#!/usr/bin/env python3
"""Basic tests for orch.investigate skill."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _match_patterns, _extract_error_signals

REPORT_IMPORT_ERROR = {
    "pipeline_success": False,
    "results": {
        "stage7_testing": {
            "unit": {
                "output": "ERROR tests/test_api.py::test_health\nModuleNotFoundError: No module named 'fastapi'\n1 error"
            }
        }
    }
}

REPORT_404 = {
    "pipeline_success": False,
    "results": {
        "stage7_testing": {
            "unit": {
                "output": "FAILED tests/test_api.py::test_get_users - AssertionError: assert 404 == 200\n1 failed"
            }
        }
    }
}

REPORT_CLEAN = {
    "pipeline_success": True,
    "results": {
        "stage7_testing": {
            "unit": {"output": "5 passed"}
        },
        "stage13_local": {"verified": True}
    }
}


def test_import_error_detected():
    signals = _extract_error_signals(REPORT_IMPORT_ERROR)
    hypotheses = _match_patterns(signals, [])
    assert any(h["pattern_id"] == "P001" for h in hypotheses), "P001 not matched"
    print(f"[OK] import error -> P001 matched (confidence={hypotheses[0]['confidence']}%)")


def test_404_detected():
    signals = _extract_error_signals(REPORT_404)
    hypotheses = _match_patterns(signals, [])
    assert any(h["pattern_id"] == "P006" for h in hypotheses), f"P006 not matched: {[h['pattern_id'] for h in hypotheses]}"
    print(f"[OK] 404 error -> P006 matched")


def test_clean_pipeline_no_errors():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(json.dumps(REPORT_CLEAN), encoding="utf-8")
        r = run(p)
        assert r["verdict"] == "NO_ERRORS_FOUND"
        assert r["gate_pass"]
        print(f"[OK] clean pipeline -> NO_ERRORS_FOUND")


def test_investigation_report_written():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "pipeline-report.json").write_text(json.dumps(REPORT_IMPORT_ERROR), encoding="utf-8")
        r = run(p)
        assert (p / "investigation-report.json").exists()
        assert r["hypotheses"]
        print(f"[OK] investigation-report.json written, {len(r['hypotheses'])} hypotheses")


if __name__ == "__main__":
    test_import_error_detected()
    test_404_detected()
    test_clean_pipeline_no_errors()
    test_investigation_report_written()
    print("ALL TESTS PASSED")
