#!/usr/bin/env python3
"""
Zero-to-One: measurable checks for roadmap claims (stdout only; no temp reports).
Run: python .vision/scripts/verify-roadmap-evidence.py
Exit 0 if core PASS, 1 if any FAIL.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def ok(name: str, detail: str = "") -> dict:
    return {"name": name, "pass": True, "detail": detail}


def fail(name: str, detail: str) -> dict:
    return {"name": name, "pass": False, "detail": detail}


def check_skills_packages() -> dict:
    skills = ROOT / "skills"
    if not skills.is_dir():
        return fail("skills/", "missing")
    dirs = [p for p in skills.iterdir() if p.is_dir()]
    bad = []
    for d in dirs:
        if not (d / "SKILL.md").is_file():
            bad.append(d.name)
        if not (d / "scripts").is_dir():
            bad.append(f"{d.name}(no scripts/)")
    if bad:
        return fail("skill packages", ", ".join(bad[:12]))
    return ok("skill packages", f"{len(dirs)} dirs with SKILL.md + scripts/")


def check_pipeline_stages() -> dict:
    p = ROOT / ".vision" / "scripts" / "pipeline.py"
    t = p.read_text(encoding="utf-8", errors="replace")
    if "15 STAGE" in t or "[STAGE 15/15]" in t:
        return ok("pipeline.py stages", "15-stage markers present")
    return fail("pipeline.py stages", "15-stage markers not found")


def check_gate_cross_validation() -> dict:
    p = ROOT / ".vision" / "scripts" / "gate.py"
    t = p.read_text(encoding="utf-8", errors="replace")
    if "check_cross_validation" in t and "Cross-Validation" in t:
        return ok("gate cross-validation", "check_cross_validation present")
    return fail("gate cross-validation", "missing")


def check_design_quality() -> dict:
    p = ROOT / "skills" / "design.validator" / "scripts" / "run.py"
    if not p.is_file():
        return fail("check_design_quality", "design.validator run.py missing")
    t = p.read_text(encoding="utf-8", errors="replace")
    if "check_design_quality" in t:
        return ok("check_design_quality", "in design.validator")
    return fail("check_design_quality", "function not found")


def check_vision_cli_commands() -> dict:
    p = ROOT / ".vision" / "bin" / "vision.py"
    t = p.read_text(encoding="utf-8", errors="replace")
    required = (
        "retro",
        "canary",
        "learn",
        "autoplan",
        "ship",
        "investigate",
        "benchmark",
        "guard",
        "design-consult",
        "multi",
    )
    missing = [c for c in required if f"'{c}':" not in t]
    if missing:
        return fail("vision.py commands", "missing: " + ", ".join(missing))
    return ok("vision.py gstack commands", ", ".join(required))


def check_ops_ship_greptile() -> dict:
    p = ROOT / "skills" / "ops.ship" / "scripts" / "run.py"
    t = p.read_text(encoding="utf-8", errors="replace")
    if "_classify_code_review_findings" in t:
        return ok("ops.ship Greptile", "_classify_code_review_findings")
    return fail("ops.ship Greptile", "classifier missing")


def main() -> int:
    checks = [
        check_skills_packages(),
        check_pipeline_stages(),
        check_gate_cross_validation(),
        check_design_quality(),
        check_vision_cli_commands(),
        check_ops_ship_greptile(),
    ]
    print("=" * 64)
    print("ROADMAP EVIDENCE CHECK (Zero-to-One)")
    print("=" * 64)
    bad = 0
    for c in checks:
        st = "PASS" if c["pass"] else "FAIL"
        print(f"  [{st}] {c['name']}: {c['detail']}")
        if not c["pass"]:
            bad += 1
    print("=" * 64)
    print("NOTE: roadmap narrative rows (e.g. 22 skills) may differ from repo counts;")
    print("      use skills/ count and this script for evidence.")
    print("=" * 64)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
