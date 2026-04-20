#!/usr/bin/env python3
"""
PRD Quality Analyzer — delegates to prd.normalize skill.
The authoritative PRD scoring lives in skills/prd.normalize/scripts/normalize.py.
This module provides a thin wrapper for backward compatibility.
"""

import sys
import json
import subprocess
from pathlib import Path

_ROOT = Path(__file__).parent.parent.parent.parent  # VisionStudioOS root
_NORMALIZE = _ROOT / "skills" / "prd.normalize" / "scripts" / "normalize.py"


def analyze_prd(prd_file_or_dir: str) -> dict:
    """Run PRD analysis via normalize.py and return the report dict."""
    target = Path(prd_file_or_dir)
    # normalize.py accepts a feature_dir; if a file is given, use its parent
    feature_dir = target if target.is_dir() else target.parent

    if not _NORMALIZE.exists():
        return {"error": f"normalize.py not found: {_NORMALIZE}", "score": 0, "health": "ERROR"}

    result = subprocess.run(
        [sys.executable, str(_NORMALIZE), str(feature_dir)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
    )

    report_file = feature_dir / "feature.prd.report.json"
    if report_file.exists():
        try:
            return json.loads(report_file.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            pass

    # Fallback: parse stdout
    score = 0
    health = "RED"
    for line in result.stdout.splitlines():
        if "Score:" in line:
            import re
            m = re.search(r"Score:\s*(\d+)", line)
            if m:
                score = int(m.group(1))
        if "GREEN" in line:
            health = "GREEN"
        elif "YELLOW" in line:
            health = "YELLOW"
    return {"score": score, "health": health, "stdout": result.stdout}


def main():
    if len(sys.argv) < 2:
        print("Usage: python prd-analyzer.py <prd_file_or_feature_dir>")
        sys.exit(1)

    report = analyze_prd(sys.argv[1])
    score = report.get("score", 0)
    health = report.get("health", "ERROR")
    print(f"PRD Score: {score}/100 ({health})")

    sections = report.get("section_scores", {})
    for sec, s in sections.items():
        flag = "OK" if s >= 4 else ("!" if s > 0 else "MISSING")
        print(f"  {sec:<25} {s}/6  {flag}")

    for w in report.get("warnings", []):
        print(f"  [WARN] {w}")

    return 0 if health != "ERROR" else 1


if __name__ == "__main__":
    sys.exit(main())
