#!/usr/bin/env python3
"""
Vision OS Local Test Automation
Runs pytest against a feature directory's tests/ folder.
Usage: python test-local.py <feature_dir>
"""

import sys
import subprocess
from pathlib import Path


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    test_dir = feature_dir / "tests"
    backend_dir = feature_dir / "code" / "backend"

    if not test_dir.exists():
        print(f"[SKIP] No tests/ directory in {feature_dir}")
        return 0

    # Install deps
    req = backend_dir / "requirements.txt"
    if req.exists():
        subprocess.run(
            [sys.executable, "-m", "pip", "install", "-r", str(req), "-q"],
            capture_output=True,
        )

    # Run pytest
    result = subprocess.run(
        [sys.executable, "-m", "pytest", str(test_dir), "-v", "--tb=short"],
        capture_output=False,
        encoding='utf-8',
        errors='replace',
        cwd=str(feature_dir),
    )
    return result.returncode


if __name__ == "__main__":
    sys.exit(main())
