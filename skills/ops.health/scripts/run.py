#!/usr/bin/env python3
"""Health Check Execution Skill"""
import sys
from pathlib import Path

def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    
    # Check required files exist
    checks = {
        "PRD": feature_dir / "feature.spec.md",
        "Code": feature_dir / "code",
        "Tasks": feature_dir / "feature.tasks.md",
    }
    
    passed = 0
    for name, path in checks.items():
        if path.exists():
            print(f"[OK] {name}: {path.name}")
            passed += 1
        else:
            print(f"[FAIL] {name}: Not found")
    
    print(f"\nHealth: {passed}/{len(checks)} checks passed")
    return 0 if passed == len(checks) else 1

if __name__ == "__main__":
    sys.exit(main())
