#!/usr/bin/env python3
"""
Vision OS 100% Quality Gate
Gate Is Final Judge - 100% 통과 필수
"""

import os
import sys
import json
import subprocess
from pathlib import Path
from datetime import datetime

def check_prd_quality(feature_dir):
    """PRD 품질 체크 (100% 목표)"""
    prd_file = feature_dir / "feature.spec.md"
    if not prd_file.exists():
        return 0, "PRD not found"
    
    content = prd_file.read_text(encoding='utf-8').lower()
    required_sections = [
        ("feature specification", "Title"),
        ("overview", "Overview"),
        ("requirements", "Requirements"),
        ("technical", "Technical Design"),
        ("success criteria", "Success Criteria")
    ]
    
    score = 0
    missing = []
    for keyword, name in required_sections:
        if keyword in content:
            score += 20
        else:
            missing.append(name)
    
    if score == 100:
        return 100, "PRD complete"
    else:
        return score, f"Missing: {', '.join(missing)}"

def check_code_generation(feature_dir):
    """코드 생성 체크 (100% 목표)"""
    code_dir = feature_dir / "code"
    if not code_dir.exists():
        return 0, "Code directory not found"
    
    required_dirs = ["backend", "frontend", "database", "deployment"]
    score = 0
    
    for dir_name in required_dirs:
        if (code_dir / dir_name).exists():
            score += 25
    
    return score, "All code generated" if score == 100 else f"Missing directories ({score}%)"

def check_tests(feature_dir):
    """테스트 체크 (100% 목표)"""
    tests_dir = feature_dir / "tests"
    if not tests_dir.exists():
        return 0, "Tests directory not found"
    
    # Run pytest from feature directory
    try:
        result = subprocess.run(
            ["python", "-m", "pytest", "tests", "-v", "--tb=short"],
            cwd=str(feature_dir),
            capture_output=True,
            text=True,
            timeout=30
        )
        
        # Check if tests ran
        if "no tests ran" in result.stdout.lower():
            return 0, "No tests found"
        
        # Check for warnings
        if "passed" in result.stdout.lower():
            if "warnings" in result.stdout.lower() and "deprecation" in result.stdout.lower():
                return 95, "Tests passed with warnings"
            return 100, "All tests passed"
        else:
            return 0, f"Tests failed"
    except Exception as e:
        return 0, f"Test execution error: {str(e)}"

def check_design_quality(feature_dir):
    """디자인 품질 체크 (100% 목표)"""
    design_file = feature_dir / "design.tokens.md"
    if not design_file.exists():
        return 0, "Design tokens not found"
    
    content = design_file.read_text(encoding='utf-8')
    required_tokens = ["colors", "typography", "spacing", "components"]
    
    score = 0
    for token in required_tokens:
        if token.lower() in content.lower():
            score += 25
    
    return score, "Design complete" if score == 100 else f"Missing tokens ({score}%)"

def check_security(feature_dir):
    """보안 체크 (100% 목표)"""
    backend_dir = feature_dir / "code" / "backend"
    if not backend_dir.exists():
        return 0, "Backend not found"
    
    score = 0
    issues = []
    
    # Check for authentication
    for py_file in backend_dir.glob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        if "auth" in content.lower() or "encrypt" in content.lower():
            score += 34
            break
    else:
        issues.append("No authentication")
    
    # Check for CORS
    for py_file in backend_dir.glob("*.py"):
        content = py_file.read_text(encoding='utf-8')
        if "cors" in content.lower():
            score += 33
            break
    else:
        issues.append("No CORS config")
    
    # Check for dependencies
    if (backend_dir / "requirements.txt").exists():
        score += 33
    else:
        issues.append("No requirements.txt")
    
    return score, "Security complete" if score >= 100 else f"Issues: {', '.join(issues)}"

def check_deployment(feature_dir):
    """배포 체크 (100% 목표)"""
    deployment_dir = feature_dir / "code" / "deployment"
    if not deployment_dir.exists():
        return 0, "Deployment not found"
    
    score = 0
    
    # Check Docker Compose
    if (deployment_dir / "docker-compose.yml").exists():
        score += 50
    
    # Check CI/CD
    if (deployment_dir / ".github" / "workflows" / "ci.yml").exists():
        score += 50
    elif any(deployment_dir.glob("*.yml")):
        score += 50
    
    return score, "Deployment ready" if score == 100 else f"Missing configs ({score}%)"

def run_quality_gate(feature_path):
    """100% Quality Gate 실행"""
    feature_dir = Path(feature_path)
    
    print("=" * 70)
    print("VISION OS 100% QUALITY GATE")
    print("=" * 70)
    print(f"Feature: {feature_dir.name}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)
    print()
    
    checks = [
        ("PRD Quality", check_prd_quality),
        ("Code Generation", check_code_generation),
        ("Tests", check_tests),
        ("Design Quality", check_design_quality),
        ("Security", check_security),
        ("Deployment", check_deployment)
    ]
    
    results = {}
    total_score = 0
    
    for i, (name, check_func) in enumerate(checks, 1):
        print(f"[{i}/{len(checks)}] {name} Check")
        score, message = check_func(feature_dir)
        results[name] = {"score": score, "message": message}
        total_score += score
        
        if score == 100:
            print(f"  [OK] [100%] {message}")
        elif score >= 95:
            print(f"  [WARN] [{score}%] {message}")
        else:
            print(f"  [FAIL] [{score}%] {message}")
        print()
    
    avg_score = total_score // len(checks)
    
    print("=" * 70)
    print("QUALITY GATE RESULTS")
    print("=" * 70)
    
    for name, result in results.items():
        status = "PASS" if result["score"] >= 95 else "FAIL"
        print(f"[{status}] {name}: {result['score']}%")
    
    print("-" * 70)
    print(f"TOTAL SCORE: {avg_score}%")
    print("=" * 70)
    
    if avg_score >= 100:
        print("STATUS: [APPROVED] 100% Quality Achieved!")
        return 0
    elif avg_score >= 95:
        print("STATUS: [WARNING] Near 100% (95%+) - Minor fixes needed")
        return 1
    else:
        print(f"STATUS: [BLOCKED] Must achieve 100% (current: {avg_score}%)")
        return 1

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python vision-gate-100.py <feature_path>")
        sys.exit(1)
    
    exit_code = run_quality_gate(sys.argv[1])
    sys.exit(exit_code)
