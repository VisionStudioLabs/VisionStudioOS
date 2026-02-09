#!/usr/bin/env python3
"""
Vision OS 100% Quality Gate
모든 검증 항목 100% 통과 필수
"""

import sys
import subprocess
from pathlib import Path
from datetime import datetime
import json

class QualityGate100:
    
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.root = Path(__file__).parent.parent.parent
        self.score = {
            "prd_quality": 0,
            "code_generation": 0,
            "tests": 0,
            "design": 0,
            "security": 0,
            "deployment": 0,
            "total": 0
        }
        
    def run_command(self, cmd, cwd=None):
        """Run command"""
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, shell=True)
        return result.returncode == 0, result.stdout, result.stderr
    
    def check_prd_quality(self):
        """PRD Quality - 100% required"""
        print("\n[1/6] PRD Quality Check")
        prd_file = self.feature_dir / "feature.spec.md"
        
        if not prd_file.exists():
            print("  [0%] PRD file missing")
            return 0
        
        content = prd_file.read_text(encoding='utf-8', errors='ignore')
        score = 0
        
        # Required sections (60%)
        required = ["Overview", "Requirements", "Technical"]
        found = sum(1 for s in required if s in content)
        score += (found / len(required)) * 60
        
        # Content length (20%)
        if len(content) >= 500:
            score += 20
        elif len(content) >= 200:
            score += 10
        
        # Quality indicators (20%)
        quality_words = ["user", "system", "feature", "requirement"]
        found_quality = sum(1 for w in quality_words if w.lower() in content.lower())
        score += (found_quality / len(quality_words)) * 20
        
        self.score["prd_quality"] = int(score)
        print(f"  [{int(score)}%] PRD Quality")
        return score
    
    def check_code_generation(self):
        """Code Generation - 100% required"""
        print("\n[2/6] Code Generation Check")
        
        code_dir = self.feature_dir / "code"
        if not code_dir.exists():
            print("  [0%] No code directory")
            return 0
        
        score = 0
        required_dirs = {
            "backend": 25,
            "frontend": 25,
            "database": 25,
            "deployment": 25
        }
        
        for dir_name, points in required_dirs.items():
            dir_path = code_dir / dir_name
            if dir_path.exists() and list(dir_path.iterdir()):
                score += points
                print(f"  [OK] {dir_name}")
            else:
                print(f"  [MISS] {dir_name}")
        
        self.score["code_generation"] = int(score)
        print(f"  [{int(score)}%] Code Generation")
        return score
    
    def check_tests(self):
        """Tests - 100% required"""
        print("\n[3/6] Tests Check")
        
        test_dir = self.feature_dir / "tests"
        if not test_dir.exists():
            print("  [0%] No tests directory")
            return 0
        
        # Check if test files exist
        test_files = list(test_dir.glob("test_*.py"))
        if not test_files:
            print("  [0%] No test files")
            return 0
        
        # Run pytest with proper path
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            backend_dir = self.feature_dir / "backend"
        
        # Add backend to Python path
        import os
        old_path = os.environ.get('PYTHONPATH', '')
        os.environ['PYTHONPATH'] = f"{backend_dir};{old_path}"
        
        success, stdout, stderr = self.run_command(
            f"python -m pytest {test_dir} -v --tb=short",
            cwd=self.feature_dir
        )
        
        os.environ['PYTHONPATH'] = old_path
        
        if success and "passed" in stdout:
            score = 100
            # Count passed tests
            import re
            matches = re.findall(r'(\d+) passed', stdout)
            if matches:
                print(f"  [100%] {matches[0]} tests passed")
            else:
                print(f"  [100%] All tests passed")
        else:
            score = 0
            print(f"  [0%] Tests failed or not run")
        
        self.score["tests"] = int(score)
        return score
    
    def check_design(self):
        """Design Quality - 100% required"""
        print("\n[4/6] Design Quality Check")
        
        design_file = self.feature_dir / "design.tokens.md"
        score = 0
        
        if design_file.exists():
            content = design_file.read_text(encoding='utf-8', errors='ignore')
            
            # Check design elements
            elements = ["color", "typography", "spacing", "component"]
            found = sum(1 for e in elements if e.lower() in content.lower())
            score = (found / len(elements)) * 100
            
            print(f"  [{int(score)}%] Design tokens present")
        else:
            print("  [0%] No design tokens")
        
        self.score["design"] = int(score)
        return score
    
    def check_security(self):
        """Security - 100% required"""
        print("\n[5/6] Security Check")
        
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            print("  [0%] No backend to check")
            return 0
        
        score = 0
        checks = {
            "auth.py": 40,  # Authentication
            "CORS": 30,     # CORS config
            "requirements.txt": 30  # Dependencies
        }
        
        # Check auth file
        if (backend_dir / "auth.py").exists():
            score += checks["auth.py"]
            print("  [OK] Authentication")
        else:
            print("  [MISS] Authentication")
        
        # Check CORS
        main_file = backend_dir / "main.py"
        if main_file.exists():
            content = main_file.read_text(encoding='utf-8', errors='ignore')
            if "CORS" in content or "cors" in content:
                score += checks["CORS"]
                print("  [OK] CORS configured")
            else:
                print("  [MISS] CORS")
        
        # Check requirements
        if (backend_dir / "requirements.txt").exists():
            score += checks["requirements.txt"]
            print("  [OK] Dependencies")
        else:
            print("  [MISS] Dependencies")
        
        self.score["security"] = int(score)
        print(f"  [{int(score)}%] Security")
        return score
    
    def check_deployment(self):
        """Deployment - 100% required"""
        print("\n[6/6] Deployment Check")
        
        deploy_dir = self.feature_dir / "code" / "deployment"
        if not deploy_dir.exists():
            print("  [0%] No deployment config")
            return 0
        
        score = 0
        
        # Docker Compose (60%)
        if (deploy_dir / "docker-compose.yml").exists():
            score += 60
            print("  [OK] Docker Compose")
        else:
            print("  [MISS] Docker Compose")
        
        # CI/CD (40%)
        ci_dir = self.feature_dir / ".github" / "workflows"
        if ci_dir.exists() and list(ci_dir.glob("*.yml")):
            score += 40
            print("  [OK] CI/CD Pipeline")
        else:
            print("  [MISS] CI/CD")
        
        self.score["deployment"] = int(score)
        print(f"  [{int(score)}%] Deployment")
        return score
    
    def run_gate(self):
        """Run 100% quality gate"""
        print("="*70)
        print("VISION OS 100% QUALITY GATE")
        print("="*70)
        print(f"Feature: {self.feature_dir.name}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*70)
        
        # Run all checks
        self.check_prd_quality()
        self.check_code_generation()
        self.check_tests()
        self.check_design()
        self.check_security()
        self.check_deployment()
        
        # Calculate total
        total = sum(self.score.values()) / 6
        self.score["total"] = int(total)
        
        # Results
        print("\n" + "="*70)
        print("QUALITY GATE RESULTS")
        print("="*70)
        
        for category, score in self.score.items():
            if category != "total":
                status = "[PASS]" if score == 100 else "[FAIL]"
                print(f"{status} {category.replace('_', ' ').title()}: {score}%")
        
        print("-"*70)
        print(f"TOTAL SCORE: {self.score['total']}%")
        print("="*70)
        
        if self.score["total"] == 100:
            print("STATUS: [100% PASS] Ready for production deployment")
            print("="*70)
            return True
        else:
            print(f"STATUS: [BLOCKED] Must achieve 100% (current: {self.score['total']}%)")
            print("="*70)
            return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python quality-gate-100.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    gate = QualityGate100(feature_dir)
    
    success = gate.run_gate()
    
    # Save report
    report_file = Path(feature_dir) / "quality-gate-report.json"
    with open(report_file, 'w') as f:
        json.dump(gate.score, f, indent=2)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
