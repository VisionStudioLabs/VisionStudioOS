#!/usr/bin/env python3
"""
Security Scanner — delegates to analyzers/security-analyzer.py.
Outputs JSON score for pipeline consumption.
"""

import sys
import json
import subprocess
from pathlib import Path

_ROOT = Path(__file__).parent.parent.parent.parent.parent  # VisionStudioOS root
_ANALYZER = _ROOT / ".vision" / "scripts" / "analyzers" / "security-analyzer.py"


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    code_dir = feature_dir / "code"

    if not _ANALYZER.exists():
        # Fallback: basic CORS check
        main_py = code_dir / "backend" / "main.py"
        has_cors = False
        if main_py.exists():
            has_cors = "CORSMiddleware" in main_py.read_text(encoding="utf-8", errors="ignore")
        score = 80 if has_cors else 40
        print(json.dumps({"score": score, "issues": [] if has_cors else ["CORS not configured"]}))
        return 0 if score >= 80 else 1

    result = subprocess.run(
        [sys.executable, str(_ANALYZER), str(code_dir)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120
    )

    # Parse score from analyzer output
    score = 0
    issues = []
    for line in result.stdout.splitlines():
        if "[TOTAL]" in line or "[FINAL]" in line:
            import re
            m = re.search(r"([\d.]+)/100", line)
            if m:
                score = float(m.group(1))
        if "[--]" in line:
            issues.append(line.strip())

    print(result.stdout)
    print(json.dumps({"score": score, "issues": issues}))
    return 0 if score >= 80 else 1


if __name__ == "__main__":
    sys.exit(main())
