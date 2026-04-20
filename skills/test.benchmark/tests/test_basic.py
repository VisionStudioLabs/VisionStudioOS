#!/usr/bin/env python3
"""Basic tests for test.benchmark skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _score_endpoint, _extract_routes

MAIN_PY = """
from fastapi import FastAPI
app = FastAPI()

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/users")
def list_users():
    return []
"""


def test_no_code_passes():
    with tempfile.TemporaryDirectory() as d:
        r = run(Path(d))
        assert r["gate_pass"]
        assert r["score"] == 100
        print("[OK] no code -> gate_pass=True, score=100")


def test_score_fast_endpoint():
    metrics = {"p95": 5, "errors": 0, "runs": 10}
    score, regr = _score_endpoint(metrics, {})
    assert score >= 95, f"Expected >= 95, got {score}"
    print(f"[OK] fast endpoint (p95=5ms) -> score={score}")


def test_score_slow_endpoint():
    metrics = {"p95": 600, "errors": 0, "runs": 10}
    score, regr = _score_endpoint(metrics, {})
    assert score < 60, f"Expected < 60, got {score}"
    print(f"[OK] slow endpoint (p95=600ms) -> score={score}")


def test_regression_detected():
    metrics = {"p95": 300, "errors": 0, "runs": 10}
    baseline = {"p95": 100}  # 200% regression
    score, regr = _score_endpoint(metrics, baseline)
    assert regr > 100, f"Expected regression > 100%, got {regr}"
    print(f"[OK] regression detected: +{regr:.0f}%")


def test_extract_routes():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        backend = p / "code" / "backend"
        backend.mkdir(parents=True)
        (backend / "main.py").write_text(MAIN_PY, encoding="utf-8")
        routes = _extract_routes(backend / "main.py")
        assert len(routes) >= 1
        assert any(path == "/health" for _, path in routes)
        print(f"[OK] extracted {len(routes)} routes: {routes}")


if __name__ == "__main__":
    test_no_code_passes()
    test_score_fast_endpoint()
    test_score_slow_endpoint()
    test_regression_detected()
    test_extract_routes()
    print("ALL TESTS PASSED")
