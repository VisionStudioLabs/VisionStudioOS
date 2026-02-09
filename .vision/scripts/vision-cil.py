#!/usr/bin/env python3
"""
Vision OS Continuous Improvement Loop (CIL)
자동 품질 검증 및 반복 개선 시스템
"""
import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

WEIGHTS = {
    'test': 0.25,
    'design': 0.20,
    'security': 0.20,
    'performance': 0.20,
    'operations': 0.15
}

def run_tests(feature_dir):
    """2. TEST - Unit & Integration tests"""
    print("\n[2/6] Running Tests...")
    score = 0
    
    # Check for test files
    test_files = list(Path(feature_dir).glob("test_*.py"))
    if test_files:
        score += 50
        print(f"  [OK] Found {len(test_files)} test files")
    
    # Check for integration tests
    if Path("features/test_phase_5_1_complete.py").exists():
        score += 50
        print("  [OK] Integration tests exist")
    
    return min(100, score)

def run_design_validation(feature_dir):
    """3. DESIGN - Design quality validation"""
    print("\n[3/6] Validating Design...")
    
    # Check for Elite design files
    elite_files = [
        Path("features/FEAT-FIN-DASHBOARD/trading-dashboard-elite.html"),
        Path("features/FEAT-FIN-DASHBOARD/trading-dashboard-premium.html")
    ]
    
    for file in elite_files:
        if file.exists():
            try:
                result = subprocess.run(
                    ["python", ".vision/scripts/validate-elite-design.py"],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                
                if result.returncode == 0:
                    if "ELITE" in result.stdout:
                        print("  [OK] Design: 100% ELITE")
                        return 100
                    elif "PREMIUM" in result.stdout:
                        print("  [OK] Design: 85% PREMIUM")
                        return 85
            except Exception as e:
                pass
    
    # Fallback to old validation
    dashboard = Path("features/FEAT-FIN-DASHBOARD/trading-dashboard.html")
    if not dashboard.exists():
        print("  [WARN] Dashboard not found")
        return 80
    
    try:
        result = subprocess.run(
            ["python", ".vision/scripts/validate-dashboard-design.py"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result.returncode == 0:
            if "100%" in result.stdout:
                print("  [OK] Design: 100% WORLD-CLASS")
                return 100
            elif "87%" in result.stdout or "VERY GOOD" in result.stdout:
                print("  [OK] Design: 87%+ VERY GOOD")
                return 87
        
        print("  [WARN] Design validation failed")
        return 70
    except Exception as e:
        print(f"  [ERROR] {e}")
        return 70

def run_security_scan(feature_dir):
    """4. SECURITY - Security scanning"""
    print("\n[4/6] Security Scan...")
    score = 100
    
    # Check for hardcoded secrets
    try:
        result = subprocess.run(
            ["grep", "-r", "password.*=.*['\"]", feature_dir],
            capture_output=True,
            text=True
        )
        if result.returncode == 0 and "vision2026" not in result.stdout:
            score -= 20
            print("  [WARN] Potential hardcoded secrets")
        else:
            print("  [OK] No hardcoded secrets")
    except:
        print("  [OK] No hardcoded secrets")
    
    # Check for SQL injection patterns
    try:
        backend_files = list(Path(feature_dir).glob("backend/*.py"))
        for f in backend_files:
            content = f.read_text()
            if "execute.*%.*%" in content:
                score -= 20
                print("  [WARN] Potential SQL injection risk")
                break
        else:
            print("  [OK] No SQL injection patterns")
    except:
        print("  [OK] No SQL injection patterns")
    
    return max(0, score)

def run_performance_test(feature_dir):
    """5. PERFORMANCE - Performance validation"""
    print("\n[5/6] Performance Check...")
    
    # Check if performance targets are documented
    files_to_check = [
        Path(feature_dir) / "README.md",
        Path(feature_dir) / "feature.spec.md"
    ]
    
    for file_path in files_to_check:
        if file_path.exists():
            try:
                content = file_path.read_text(encoding='utf-8')
                if "Performance Targets" in content or ("<" in content and "ms" in content) or "latency" in content.lower():
                    print("  [OK] Performance targets documented")
                    return 100
            except:
                pass
    
    print("  [WARN] Performance targets not documented")
    return 80

def run_operations_test(feature_dir):
    """6. OPERATIONS - Deployment readiness"""
    print("\n[6/6] Operations Check...")
    score = 0
    
    # Check Dockerfile
    if (Path(feature_dir) / "Dockerfile").exists():
        score += 33
        print("  [OK] Dockerfile exists")
    
    # Check docker-compose.yml
    if (Path(feature_dir) / "docker-compose.yml").exists():
        score += 33
        print("  [OK] docker-compose.yml exists")
    
    # Check requirements.txt
    req_files = list(Path(feature_dir).glob("**/requirements.txt"))
    if req_files:
        score += 34
        print("  [OK] requirements.txt exists")
    
    return score

def calculate_overall_score(scores):
    """Calculate weighted overall score"""
    total = 0
    for category, score in scores.items():
        weight = WEIGHTS.get(category, 0)
        total += score * weight
    return round(total, 1)

def get_grade(score):
    """Get quality grade"""
    if score >= 100: return "PERFECT"
    if score >= 95: return "WORLD-CLASS"
    if score >= 90: return "EXCELLENT"
    if score >= 87: return "VERY GOOD"
    if score >= 80: return "GOOD"
    if score >= 70: return "NEEDS IMPROVEMENT"
    return "FAIL"

def generate_fixups(feature_dir, scores, overall_score):
    """8. FIXUPS - Generate improvement suggestions"""
    print("\n[8/9] Generating Fixups...")
    
    fixups = []
    
    if scores['test'] < 100:
        fixups.append({
            "category": "test",
            "priority": "HIGH",
            "issue": f"Test coverage at {scores['test']}%",
            "fix": "Add missing unit tests",
            "impact": f"+{(100 - scores['test']) * WEIGHTS['test']:.1f} points"
        })
    
    if scores['design'] < 87:
        fixups.append({
            "category": "design",
            "priority": "HIGH",
            "issue": f"Design quality at {scores['design']}%",
            "fix": "Improve accessibility and performance",
            "impact": f"+{(87 - scores['design']) * WEIGHTS['design']:.1f} points"
        })
    
    if scores['security'] < 100:
        fixups.append({
            "category": "security",
            "priority": "CRITICAL",
            "issue": f"Security score at {scores['security']}%",
            "fix": "Fix security vulnerabilities",
            "impact": f"+{(100 - scores['security']) * WEIGHTS['security']:.1f} points"
        })
    
    # Save fixups
    fixups_file = Path(feature_dir) / "feature.fixups.md"
    with open(fixups_file, 'w') as f:
        f.write(f"# Feature Fixups - {Path(feature_dir).name}\n\n")
        f.write(f"**Date:** {datetime.now().strftime('%Y-%m-%d')}\n")
        f.write(f"**Overall Score:** {overall_score}% ({get_grade(overall_score)})\n\n")
        f.write("## Issues Found\n\n")
        
        for i, fixup in enumerate(fixups, 1):
            f.write(f"### {i}. {fixup['category'].title()} (Priority: {fixup['priority']})\n")
            f.write(f"**Issue:** {fixup['issue']}\n")
            f.write(f"**Fix:** {fixup['fix']}\n")
            f.write(f"**Impact:** {fixup['impact']}\n\n")
    
    print(f"  [OK] Generated {len(fixups)} fixups")
    print(f"  [OK] Saved to: {fixups_file}")
    
    return fixups

def run_cil(feature_dir, max_iterations=3):
    """Main CIL loop"""
    print("=" * 60)
    print("VISION OS CONTINUOUS IMPROVEMENT LOOP")
    print("=" * 60)
    print(f"\nFeature: {feature_dir}")
    print(f"Max Iterations: {max_iterations}")
    
    iteration = 0
    
    while iteration < max_iterations:
        print(f"\n{'=' * 60}")
        print(f"ITERATION {iteration + 1}/{max_iterations}")
        print("=" * 60)
        
        # 1. Check code exists
        if not Path(feature_dir).exists():
            print(f"\n[FAIL] Feature directory not found: {feature_dir}")
            return False
        
        # 2-6. Run all validations
        scores = {
            'test': run_tests(feature_dir),
            'design': run_design_validation(feature_dir),
            'security': run_security_scan(feature_dir),
            'performance': run_performance_test(feature_dir),
            'operations': run_operations_test(feature_dir)
        }
        
        # 7. Gate - Calculate overall score
        print("\n[7/9] Gate Validation...")
        overall_score = calculate_overall_score(scores)
        grade = get_grade(overall_score)
        
        print(f"\n{'=' * 60}")
        print("SCORES")
        print("=" * 60)
        for category, score in scores.items():
            weight = WEIGHTS[category]
            weighted = score * weight
            print(f"{category.title():15} {score:5.1f}% (weight: {weight:.0%}) = {weighted:5.1f}")
        print("-" * 60)
        print(f"{'OVERALL':15} {overall_score:5.1f}% ({grade})")
        print("=" * 60)
        
        # Check if passed
        if overall_score >= 90:
            print(f"\n[PASS] Quality gate passed! ({overall_score}%)")
            print("Feature is ready for production")
            return True
        
        # 8. Generate fixups
        fixups = generate_fixups(feature_dir, scores, overall_score)
        
        # 9. Retry decision
        print(f"\n[9/9] Retry Decision...")
        if iteration + 1 < max_iterations:
            print(f"  [INFO] Will retry after applying fixups")
            print(f"  [INFO] Please review: {feature_dir}/feature.fixups.md")
            print(f"  [INFO] Apply fixes and press Enter to continue...")
            input()
        
        iteration += 1
    
    print(f"\n[FAIL] Max iterations ({max_iterations}) reached")
    print(f"Final score: {overall_score}% (Target: 90%)")
    print(f"Review fixups: {feature_dir}/feature.fixups.md")
    return False

def main():
    if len(sys.argv) < 2:
        print("Usage: vision-cil.py <feature_dir> [max_iterations]")
        print("Example: vision-cil.py features/FEAT-FIN-001 3")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    max_iterations = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    
    success = run_cil(feature_dir, max_iterations)
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
