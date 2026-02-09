#!/usr/bin/env python3
"""
Enhanced Pipeline with Code Generation
Step 1-6: Documents
Step 7-10: Actual Code
"""

import sys
import subprocess
from pathlib import Path

def run_skill(skill_path, feature_dir):
    """Run a skill script"""
    result = subprocess.run(
        ["python", skill_path, feature_dir],
        capture_output=True,
        text=True
    )
    print(result.stdout)
    return result.returncode == 0

def main():
    if len(sys.argv) < 2:
        print("Usage: python pipeline-enhanced.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    root = Path(__file__).parent.parent.parent
    
    print("Enhanced Pipeline Starting...")
    print(f"Feature: {feature_dir}")
    print()
    
    # Step 1-6: Documents
    steps = [
        ("PRD Normalize", root / "skills/prd.normalize/scripts/normalize.py"),
        ("Tasks Generate", root / "skills/tasks.generate/scripts/generate.py"),
        ("Design Tokens", root / "skills/design.tokens/scripts/generate.py"),
        ("Dev Scaffold", root / "skills/dev.scaffold/scripts/generate.py"),
        ("Test Plan", root / "skills/test.plan/scripts/generate.py"),
    ]
    
    # Step 7-10: Code Generation (NEW)
    code_steps = [
        ("Backend Code", root / "skills/code.backend/scripts/generate.py"),
        ("Frontend Code", root / "skills/code.frontend/scripts/generate.py"),
        ("Database Code", root / "skills/code.database/scripts/generate.py"),
        ("Deployment Code", root / "skills/code.deployment/scripts/generate.py"),
    ]
    
    # Execute document generation
    for i, (name, script) in enumerate(steps, 1):
        print(f"Step {i}/9: {name}")
        if not run_skill(str(script), feature_dir):
            print(f"[FAIL] {name}")
            continue
        print(f"[OK] {name}")
        print()
    
    # Execute code generation
    for i, (name, script) in enumerate(code_steps, 6):
        print(f"Step {i}/9: {name}")
        if not run_skill(str(script), feature_dir):
            print(f"[FAIL] {name}")
            continue
        print(f"[OK] {name}")
        print()
    
    print("Enhanced Pipeline Complete!")
    print()
    print("Generated:")
    print("  Documents: PRD, Tasks, Design, Tests")
    print("  Code: Backend, Frontend, Database, Deployment")

if __name__ == "__main__":
    main()
