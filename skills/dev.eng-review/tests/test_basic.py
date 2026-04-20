#!/usr/bin/env python3
"""Basic tests for dev.eng-review skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _detect_domain

PRD_ECOMMERCE = """
# E-Commerce Platform

## Purpose
Build world-class shopping platform.

## Tech Stack
- FastAPI (Python)
- PostgreSQL
- Redis
- React

## Requirements
- [ ] Product catalog with cart and checkout
- [ ] Order management
- [ ] Payment integration
"""

PRD_MINIMAL = """
# My Feature

## Purpose
Some feature.
"""


def test_ecommerce_domain():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.spec.md").write_text(PRD_ECOMMERCE, encoding="utf-8")
        report = run(p)
        assert report["gate_pass"], f"Expected pass: {report}"
        assert report["domain"] == "ecommerce"
        assert len(report["failure_modes"]) >= 3
        assert report["architecture_diagram"]
        print(f"[OK] ecommerce: score={report['score']}, failures={len(report['failure_modes'])}")


def test_minimal_prd():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.spec.md").write_text(PRD_MINIMAL, encoding="utf-8")
        report = run(p)
        # Should still generate architecture (general domain)
        assert report["architecture_diagram"]
        assert report["domain"] == "general"
        print(f"[OK] minimal PRD: domain=general, score={report['score']}")


def test_no_prd():
    with tempfile.TemporaryDirectory() as d:
        report = run(Path(d))
        assert not report["gate_pass"]
        print("[OK] no PRD returns gate_pass=False")


if __name__ == "__main__":
    test_ecommerce_domain()
    test_minimal_prd()
    test_no_prd()
    print("ALL TESTS PASSED")
