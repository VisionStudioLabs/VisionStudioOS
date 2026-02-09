#!/usr/bin/env python3
"""Feature Completion Checker - Validates all required artifacts"""
import os
import sys
from pathlib import Path

REQUIRED_FILES = {
    'critical': ['shipped.md', 'feature.spec.md'],
    'important': ['feature.tasks.md', 'feature.quality.md', 'test.plan.md'],
    'deployment': ['docker-compose.yml', 'requirements.txt'],
    'backend': ['backend/main.py', 'database/schema.sql']
}

def check_feature(feature_dir: str) -> dict:
    results = {'missing': [], 'present': [], 'score': 0}
    total_weight = 0
    
    weights = {'critical': 10, 'important': 5, 'deployment': 3, 'backend': 7}
    
    for category, files in REQUIRED_FILES.items():
        for file in files:
            path = os.path.join(feature_dir, file)
            weight = weights[category]
            total_weight += weight
            
            if os.path.exists(path):
                results['present'].append(f"[OK] {file}")
                results['score'] += weight
            else:
                results['missing'].append(f"[X] {file} ({category})")
    
    results['percentage'] = int((results['score'] / total_weight) * 100)
    return results

def main():
    if len(sys.argv) < 2:
        print("Usage: feature-completion-checker.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    feature_name = os.path.basename(feature_dir)
    
    print(f"\nChecking: {feature_name}")
    print("=" * 60)
    
    results = check_feature(feature_dir)
    
    print(f"\nCompletion: {results['percentage']}%")
    print(f"Score: {results['score']}/{results['score'] + len(results['missing']) * 5}")
    
    if results['missing']:
        print(f"\n[X] Missing ({len(results['missing'])}):")
        for item in results['missing']:
            print(f"  {item}")
    
    if results['present']:
        print(f"\n[OK] Present ({len(results['present'])}):")
        for item in results['present'][:5]:
            print(f"  {item}")
        if len(results['present']) > 5:
            print(f"  ... and {len(results['present']) - 5} more")
    
    print("\n" + "=" * 60)
    
    if results['percentage'] >= 80:
        print("[OK] READY FOR PRODUCTION")
        return 0
    elif results['percentage'] >= 60:
        print("[WARN] NEEDS IMPROVEMENT")
        return 1
    else:
        print("[FAIL] NOT READY")
        return 2

if __name__ == "__main__":
    sys.exit(main())
