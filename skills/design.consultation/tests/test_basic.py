#!/usr/bin/env python3
"""Basic tests for design.consultation skill."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
from run import run, _detect_domain

PRD_PAYMENT = """
# Payment Platform
## Purpose
Build world-class payment processing with Stripe integration.
## Requirements
- [ ] Payment gateway integration
- [ ] Subscription billing
- [ ] Invoice generation
"""


def test_payment_domain():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        (p / "feature.spec.md").write_text(PRD_PAYMENT, encoding="utf-8")
        r = run(p)
        assert r["gate_pass"]
        assert r["domain"] == "payment"
        assert (p / "DESIGN.md").exists()
        design = (p / "DESIGN.md").read_text(encoding="utf-8")
        assert "OKLCH" in design
        assert "typography" in design.lower()
        print(f"[OK] payment domain: risk='{r['risk_taken']}'")


def test_design_md_has_rules():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        r = run(p)
        design = (p / "DESIGN.md").read_text(encoding="utf-8")
        assert "Rules for All Future Sessions" in design
        assert "prefers-reduced-motion" in design
        print("[OK] DESIGN.md has rules section")


def test_creative_risk_present():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        r = run(p)
        assert r["risks_available"], "Should have at least 1 creative risk"
        assert r["risk_taken"]
        print(f"[OK] creative risk: {r['risk_taken']}")


def test_report_written():
    with tempfile.TemporaryDirectory() as d:
        p = Path(d)
        r = run(p)
        assert (p / "design-consultation-report.json").exists()
        assert r["score"] >= 80
        print(f"[OK] report written, score={r['score']}")


if __name__ == "__main__":
    test_payment_domain()
    test_design_md_has_rules()
    test_creative_risk_present()
    test_report_written()
    print("ALL TESTS PASSED")
