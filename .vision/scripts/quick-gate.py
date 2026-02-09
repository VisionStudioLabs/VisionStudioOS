#!/usr/bin/env python3
"""Quick Gate Validation for Features"""
import sys
import json
from pathlib import Path

def validate_feature(feature_path):
    """Validate feature artifacts"""
    path = Path(feature_path)
    
    checks = {
        'PRD': path / 'feature.spec.md',
        'Tasks': path / 'feature.tasks.md',
        'Design Tokens': path / 'design.tokens.md',
        'Design Map': path / 'design.map.md',
        'Dev Scaffold': path / 'dev.scaffold.md',
        'Test Plan': path / 'test.plan.md'
    }
    
    results = {}
    for name, file in checks.items():
        results[name] = 'PASS' if file.exists() else 'FAIL'
    
    # Summary
    passed = sum(1 for v in results.values() if v == 'PASS')
    total = len(results)
    
    print(f"\n{'='*60}")
    print(f"Gate Validation: {path.name}")
    print(f"{'='*60}")
    for name, status in results.items():
        symbol = '[PASS]' if status == 'PASS' else '[FAIL]'
        print(f"{symbol} {name}: {status}")
    print(f"{'='*60}")
    print(f"Result: {passed}/{total} checks passed")
    print(f"Status: {'PASS' if passed == total else 'FAIL'}")
    print(f"{'='*60}\n")
    
    return passed == total

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python quick-gate.py <feature_path>")
        sys.exit(1)
    
    success = validate_feature(sys.argv[1])
    sys.exit(0 if success else 1)
