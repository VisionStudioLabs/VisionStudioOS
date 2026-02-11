#!/usr/bin/env python3
"""
Vision OS Pipeline - Unified Version
Consolidates all pipeline functionality
"""

import sys
import subprocess
import time
from pathlib import Path

def run_skill(skill_name, skill_path, feature_dir):
    """Execute skill with error handling"""
    if not skill_path.exists():
        print(f"[SKIP] {skill_name} - not found")
        return True
    
    result = subprocess.run([
        sys.executable, str(skill_path), feature_dir
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"[OK] {skill_name}")
        return True
    else:
        print(f"[FAIL] {skill_name}: {result.stderr[:100]}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python pipeline.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = Path(sys.argv[1]).resolve()
    if not feature_dir.exists():
        print(f"Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    root = Path(__file__).parent.parent.parent
    start_time = time.time()
    
    print("=" * 50)
    print("VISION OS PIPELINE")
    print("=" * 50)
    print(f"Feature: {feature_dir.name}")
    print()
    
    # Core pipeline steps
    pipeline = [
        ("Context Analysis", root / ".vision/scripts/universal-context-analyzer.py"),
        ("PRD Normalize", root / "skills/prd.normalize/scripts/normalize.py"),
        ("Tasks Generate", root / "skills/tasks.generate/scripts/generate.py"),
        ("Design Tokens", root / "skills/design.tokens/scripts/generate.py"),
        ("Dev Scaffold", root / "skills/dev.scaffold/scripts/generate.py"),
        ("Test Plan", root / "skills/test.plan/scripts/generate.py"),
        ("Backend Code", root / "skills/code.backend/scripts/generate.py"),
        ("Frontend Code", root / "skills/code.frontend/scripts/generate.py"),
        ("Database Schema", root / "skills/code.database/scripts/generate.py"),
        ("Deployment Config", root / "skills/code.deployment/scripts/generate.py"),
        ("Ultimate Perfection", root / ".vision/scripts/ultimate-perfection-loop.py"),
    ]
    
    success_count = 0
    for i, (name, script) in enumerate(pipeline, 1):
        print(f"Step {i}/{len(pipeline)}: {name}")
        if run_skill(name, script, str(feature_dir)):
            success_count += 1
        print()
    
    duration = time.time() - start_time
    print("=" * 50)
    print(f"Pipeline Complete: {success_count}/{len(pipeline)} steps")
    print(f"Duration: {duration:.2f}s")
    print("=" * 50)
    
    return 0 if success_count == len(pipeline) else 1

if __name__ == "__main__":
    sys.exit(main())