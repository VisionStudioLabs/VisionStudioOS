#!/usr/bin/env python3
"""
Vision OS Enhanced Pipeline - Zero-to-One Strategy
Version: 2.0
Philosophy: One Pipeline, Nine Steps, World-Class Quality

Stage 1-5: Document Generation
Stage 6-9: Code Generation

Principles:
- AI recommends, Pipeline executes
- Gate is the final judge
- Evidence over promises
"""

import sys
import subprocess
import time
from pathlib import Path

def log(message, level="INFO"):
    """Structured logging"""
    icons = {"INFO": "ℹ️", "OK": "✅", "FAIL": "❌", "WARN": "⚠️"}
    print(f"{icons.get(level, 'ℹ️')} {message}")

def run_skill(skill_name, skill_path, feature_dir):
    """Execute a skill with error handling"""
    if not skill_path.exists():
        log(f"Skill not found: {skill_path}", "WARN")
        return False
    
    result = subprocess.run(
        [sys.executable, str(skill_path), feature_dir],
        capture_output=True,
        text=True
    )
    
    if result.returncode == 0:
        log(f"{skill_name} completed", "OK")
        return True
    else:
        log(f"{skill_name} failed: {result.stderr}", "FAIL")
        return False

def main():
    if len(sys.argv) < 2:
        log("Usage: python pipeline-enhanced.py <feature_dir>", "FAIL")
        sys.exit(1)
    
    feature_dir = Path(sys.argv[1]).resolve()
    if not feature_dir.exists():
        log(f"Feature directory not found: {feature_dir}", "FAIL")
        sys.exit(1)
    
    root = Path(__file__).parent.parent.parent
    start_time = time.time()
    
    print("="*60)
    print("🚀 Vision OS Enhanced Pipeline v2.0")
    print("="*60)
    log(f"Feature: {feature_dir.name}")
    log(f"Path: {feature_dir}")
    print()
    
    # Pipeline Definition: 9 Steps
    pipeline = [
        # Stage 1-5: Documents
        ("PRD Normalize", root / "skills/prd.normalize/scripts/normalize.py"),
        ("Tasks Generate", root / "skills/tasks.generate/scripts/generate.py"),
        ("Design Tokens", root / "skills/design.tokens/scripts/generate.py"),
        ("Dev Scaffold", root / "skills/dev.scaffold/scripts/generate.py"),
        ("Test Plan", root / "skills/test.plan/scripts/generate.py"),
        # Stage 6-9: Code
        ("Backend Code", root / "skills/code.backend/scripts/generate.py"),
        ("Frontend Code", root / "skills/code.frontend/scripts/generate.py"),
        ("Database Schema", root / "skills/code.database/scripts/generate.py"),
        ("Deployment Config", root / "skills/code.deployment/scripts/generate.py"),
    ]
    
    # Execute Pipeline
    success_count = 0
    for i, (name, script) in enumerate(pipeline, 1):
        print(f"Step {i}/9: {name}")
        if run_skill(name, script, str(feature_dir)):
            success_count += 1
        print()
    
    # Results
    duration = time.time() - start_time
    print("="*60)
    log(f"Pipeline Complete: {success_count}/9 steps succeeded")
    log(f"Duration: {duration:.2f}s")
    
    if duration <= 10:
        log("Performance: World-class (≤10s)", "OK")
    else:
        log(f"Performance: {duration:.2f}s > 10s target", "WARN")
    
    print()
    print("Generated Artifacts:")
    print("  Documents: PRD, Tasks, Design, Scaffold, Tests")
    print("  Code: Backend, Frontend, Database, Deployment")
    print("="*60)
    
    if success_count == 9:
        log("All steps completed successfully!", "OK")
        sys.exit(0)
    else:
        log(f"{9 - success_count} steps failed", "FAIL")
        sys.exit(1)

if __name__ == "__main__":
    main()
