#!/usr/bin/env python3
"""
Vision OS Gate - Quality Enforcement
모든 검증이 100% 통과해야만 다음 단계 진행
"""

import sys
import subprocess
from pathlib import Path
from datetime import datetime

class VisionGate:
    
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.root = Path(__file__).parent.parent.parent
        self.failures = []
        self.warnings = []
        
    def run_command(self, cmd, cwd=None):
        """Run command and return result"""
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, shell=True)
        return result.returncode == 0, result.stdout, result.stderr
    
    def check_prd_quality(self):
        """Check PRD quality"""
        print("\n[CHECK] PRD Quality")
        prd_file = self.feature_dir / "feature.spec.md"
        
        if not prd_file.exists():
            self.failures.append("PRD file not found")
            print("  [FAIL] PRD file missing")
            return False
        
        content = prd_file.read_text(encoding='utf-8', errors='ignore')
        
        # Check required sections
        required = ["Overview", "Requirements", "Technical"]
        missing = [s for s in required if s not in content]
        
        if missing:
            self.failures.append(f"PRD missing sections: {missing}")
            print(f"  [FAIL] Missing sections: {missing}")
            return False
        
        # Check minimum length
        if len(content) < 200:
            self.warnings.append("PRD too short")
            print("  [WARN] PRD content too short")
        
        print("  [PASS] PRD quality check")
        return True
    
    def check_code_generation(self):
        """Check if code was generated"""
        print("\n[CHECK] Code Generation")
        
        code_dir = self.feature_dir / "code"
        if not code_dir.exists():
            self.failures.append("Code directory not found")
            print("  [FAIL] No code generated")
            return False
        
        required_dirs = ["backend", "frontend", "database", "deployment"]
        missing = [d for d in required_dirs if not (code_dir / d).exists()]
        
        if missing:
            self.failures.append(f"Missing code directories: {missing}")
            print(f"  [FAIL] Missing: {missing}")
            return False
        
        print("  [PASS] All code directories present")
        return True
    
    def check_tests(self):
        """Check if tests exist and pass"""
        print("\n[CHECK] Tests")
        
        test_dir = self.feature_dir / "tests"
        if not test_dir.exists():
            self.warnings.append("No tests directory")
            print("  [WARN] No tests found")
            return True  # Warning only
        
        # Run tests with proper working directory
        import os
        original_cwd = os.getcwd()
        try:
            os.chdir(self.feature_dir)
            success, stdout, stderr = self.run_command(
                "pytest tests/ -v --tb=short",
                cwd=None
            )
        finally:
            os.chdir(original_cwd)
        
        if not success:
            self.failures.append("Tests failed")
            print("  [FAIL] Tests did not pass")
            print(f"  Output: {stdout[:200]}")
            return False
        
        print("  [PASS] All tests passed")
        return True
    
    def check_security(self):
        """Check security implementation"""
        print("\n[CHECK] Security")
        
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            self.warnings.append("No backend to check")
            print("  [SKIP] No backend")
            return True
        
        # Check for auth implementation
        auth_file = backend_dir / "auth.py"
        main_file = backend_dir / "main.py"
        
        has_auth = auth_file.exists()
        has_cors = False
        
        if main_file.exists():
            content = main_file.read_text(encoding='utf-8', errors='ignore')
            has_cors = "CORS" in content or "cors" in content
        
        if not has_auth:
            self.warnings.append("No authentication file")
            print("  [WARN] No auth.py found")
        
        if not has_cors:
            self.failures.append("CORS not configured")
            print("  [FAIL] CORS not configured")
            return False
        
        print("  [PASS] Security checks passed")
        return True
    
    def check_deployment(self):
        """Check deployment configuration"""
        print("\n[CHECK] Deployment")
        
        deploy_dir = self.feature_dir / "code" / "deployment"
        if not deploy_dir.exists():
            self.failures.append("No deployment configuration")
            print("  [FAIL] No deployment config")
            return False
        
        docker_file = deploy_dir / "docker-compose.yml"
        if not docker_file.exists():
            self.failures.append("No docker-compose.yml")
            print("  [FAIL] No docker-compose.yml")
            return False
        
        print("  [PASS] Deployment configuration present")
        return True
    
    def run_gate(self):
        """Run all gate checks"""
        print("="*70)
        print("VISION OS GATE - QUALITY ENFORCEMENT")
        print("="*70)
        print(f"Feature: {self.feature_dir.name}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        
        checks = [
            self.check_prd_quality,
            self.check_code_generation,
            self.check_tests,
            self.check_security,
            self.check_deployment,
        ]
        
        results = [check() for check in checks]
        
        # Summary
        print("\n" + "="*70)
        print("GATE RESULTS")
        print("="*70)
        
        passed = sum(results)
        total = len(results)
        
        print(f"Checks Passed: {passed}/{total}")
        
        if self.failures:
            print(f"\nFAILURES ({len(self.failures)}):")
            for f in self.failures:
                print(f"  - {f}")
        
        if self.warnings:
            print(f"\nWARNINGS ({len(self.warnings)}):")
            for w in self.warnings:
                print(f"  - {w}")
        
        print("\n" + "="*70)
        
        if self.failures:
            print("STATUS: [BLOCKED] Gate failed - fix issues before proceeding")
            print("="*70)
            return False
        elif self.warnings:
            print("STATUS: [PASS WITH WARNINGS] Gate passed with warnings")
            print("="*70)
            return True
        else:
            print("STATUS: [PASS] Gate passed - ready for deployment")
            print("="*70)
            return True

def main():
    if len(sys.argv) < 2:
        print("Usage: python vision-gate.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    gate = VisionGate(feature_dir)
    
    success = gate.run_gate()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
