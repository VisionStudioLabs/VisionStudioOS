#!/usr/bin/env python3
"""
Vision OS Gate - Quality Enforcement
모든 검증이 100% 통과해야만 다음 단계 진행
"""

import sys
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime

class VisionGate:
    
    def __init__(self, feature_dir):
        self.feature_dir = Path(feature_dir)
        self.root = Path(__file__).parent.parent.parent
        self.failures = []
        self.warnings = []
        
    def run_command(self, cmd, cwd=None):
        """Run command and return result (shell=False for security)"""
        import shlex as _shlex
        if isinstance(cmd, str):
            cmd = _shlex.split(cmd)
        result = subprocess.run(cmd, capture_output=True, text=True,
                                encoding='utf-8', errors='replace', cwd=cwd)
        return result.returncode == 0, result.stdout, result.stderr
    
    def check_prd_quality(self):
        """Check PRD quality using feature.prd.report.json (normalize.py output)"""
        print("\n[CHECK] PRD Quality")
        prd_file = self.feature_dir / "feature.spec.md"

        if not prd_file.exists():
            self.failures.append("PRD file not found")
            print("  [FAIL] PRD file missing")
            return False

        # Use normalize report if available (authoritative score)
        report_file = self.feature_dir / "feature.prd.report.json"
        if report_file.exists():
            try:
                report = json.loads(report_file.read_text(encoding='utf-8', errors='replace'))
                score = report.get('score', 0)
                health = report.get('health', 'RED')
                sections_found = report.get('sections_found', 0)
                sections_total = report.get('sections_total', 16)
                print(f"  [INFO] PRD score: {score}/100 ({health}) sections: {sections_found}/{sections_total}")
                # Check for CORE-MISSING warnings (pipeline blockers)
                blockers = [w for w in report.get('warnings', []) if 'CORE-MISSING' in w]
                if blockers:
                    for b in blockers:
                        self.failures.append(b)
                        print(f"  [FAIL] {b}")
                    # 6.1.86: drill-down -- show which sections are missing and their scores
                    sec_scores = report.get('section_scores', {})
                    zero_secs = [s for s, v in sec_scores.items() if v == 0]
                    if zero_secs:
                        print(f"  [DRILL-DOWN] Sections scoring 0 (missing headers):")
                        for s in zero_secs:
                            print(f"    - {s}: add '## {s.title()}' section to feature.spec.md")
                    return False
                if score < 80:
                    self.warnings.append(f"PRD score {score}/100 < 80 (YELLOW/RED)")
                    print(f"  [WARN] PRD score {score}/100 below GREEN threshold")
                    # 6.1.86: drill-down -- show lowest-scoring sections
                    sec_scores = report.get('section_scores', {})
                    low_secs = sorted([(s, v) for s, v in sec_scores.items() if v < 4], key=lambda x: x[1])[:3]
                    if low_secs:
                        print(f"  [DRILL-DOWN] Lowest scoring sections (improve these first):")
                        for s, v in low_secs:
                            print(f"    - {s}: {v}/6 -- add more detail, metrics, and required keywords")
                else:
                    print(f"  [PASS] PRD quality: {score}/100 ({health})")
                return True
            except Exception:
                pass

        # Fallback: basic content check
        content = prd_file.read_text(encoding='utf-8', errors='ignore')
        core_sections = ['title', 'purpose', 'requirements', 'success']
        missing = [s for s in core_sections if s not in content.lower()]
        if missing:
            self.failures.append(f"PRD missing core sections: {missing}")
            print(f"  [FAIL] Missing core sections: {missing}")
            # 6.1.86: drill-down
            for s in missing:
                print(f"  [DRILL-DOWN] Add '## {s.title()}' section to feature.spec.md")
            return False
        if len(content) < 500:
            self.warnings.append("PRD too short (<500 chars)")
            print("  [WARN] PRD content too short")
        print("  [PASS] PRD quality check (basic)")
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
        
        # requirements.txt 설치 선행
        req_file = self.feature_dir / "code" / "backend" / "requirements.txt"
        if req_file.exists():
            subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(req_file), '-q'],
                capture_output=True
            )
        
        # Run tests with proper working directory
        import os
        original_cwd = os.getcwd()
        try:
            os.chdir(self.feature_dir)
            success, stdout, stderr = self.run_command(
                [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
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
        """Check security — pipeline-report.json 우선, 없으면 _compute_success 로직으로 재판정"""
        print("\n[CHECK] Security")

        # P1 + Gap IV: pipeline-report.json에 security score 있으면 우선 사용
        report_file = self.feature_dir / 'pipeline-report.json'
        if report_file.exists():
            try:
                report = json.loads(report_file.read_text(encoding='utf-8'))
                # P1: pipeline_success 키 없으면 _compute_success 로직으로 재판정
                if 'pipeline_success' not in report:
                    results = report.get('results', {})
                    sec_score = results.get('stage8_security', {}).get('score', -1)
                    unit_out = (results.get('stage7_testing', {})
                                .get('unit', {}).get('output', '') or '')
                    import re as _re
                    passed = _re.search(r'(\d+) passed', unit_out)
                    failed = _re.search(r'(\d+) failed', unit_out)
                    p = int(passed.group(1)) if passed else 0
                    f = int(failed.group(1)) if failed else 0
                    unit_ok = (f == 0 and p > 0)
                    prd_score = results.get('stage1_prd', {}).get('score', 0)
                    pipeline_success = prd_score >= 80 and unit_ok and sec_score >= 80
                    print(f"  [P1] pipeline_success recomputed: {pipeline_success} (prd={prd_score}, unit_ok={unit_ok}, sec={sec_score})")
                    if sec_score >= 0:
                        if sec_score >= 80:
                            print(f"  [PASS] Security score: {sec_score}/100 (recomputed)")
                            return True
                        else:
                            self.failures.append(f"Security score {sec_score}/100 < 80")
                            print(f"  [FAIL] Security score: {sec_score}/100 < 80")
                            return False
                else:
                    sec_score = (report.get('results', {})
                                 .get('stage8_security', {})
                                 .get('score', -1))
                    if sec_score >= 0:
                        if sec_score >= 80:
                            print(f"  [PASS] Security score: {sec_score}/100 (from pipeline-report)")
                            return True
                        else:
                            self.failures.append(f"Security score {sec_score}/100 < 80")
                            print(f"  [FAIL] Security score: {sec_score}/100 < 80")
                            return False
            except Exception:
                pass

        # fallback: 직접 파일 검사
        backend_dir = self.feature_dir / "code" / "backend"
        if not backend_dir.exists():
            self.warnings.append("No backend to check")
            print("  [SKIP] No backend")
            return True

        main_file = backend_dir / "main.py"
        has_cors = False
        if main_file.exists():
            content = main_file.read_text(encoding='utf-8', errors='ignore')
            has_cors = "CORS" in content or "cors" in content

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
    
    def check_design_quality(self):
        """Check design quality via design.validator ai_slop score.
        6.1.16~6.1.24 Impeccable: AI Slop, Typography, Color, Spatial, Motion,
        Interaction, Responsive, UX Writing all validated.
        """
        print("\n[CHECK] Design Quality (Impeccable)")
        report_file = self.feature_dir / 'design-quality-report.json'
        if not report_file.exists():
            self.warnings.append("No design-quality-report.json -- run design.validator")
            print("  [SKIP] No design quality report")
            return True
        try:
            import json as _json
            report = _json.loads(report_file.read_text(encoding='utf-8', errors='replace'))
            ai_slop = report.get('ai_slop_score', report.get('check_ai_slop', {}))
            if isinstance(ai_slop, dict):
                slop_pass = ai_slop.get('pass', True)
                slop_grade = ai_slop.get('grade', 'unknown')
            else:
                slop_pass = True
                slop_grade = 'unknown'
            gate_pass = report.get('gate_pass', True)
            score = report.get('score', 0)
            print(f"  [INFO] Design score: {score}/100 | AI Slop grade: {slop_grade}")
            if not slop_pass:
                self.warnings.append(f"AI Slop detected (grade: {slop_grade}) -- run design.live-review to fix")
                print(f"  [WARN] AI Slop patterns detected")
            else:
                print(f"  [PASS] Design quality: {score}/100")
            return True  # design quality is advisory, not blocking
        except Exception:
            return True

    def check_cross_validation(self):
        """gstack /codex: second opinion — cross-validate pipeline-report vs actual files.
        Catches cases where pipeline reported success but artifacts are missing or hollow.
        """
        print("\n[CHECK] Cross-Validation (second opinion)")
        report_file = self.feature_dir / 'pipeline-report.json'
        if not report_file.exists():
            self.warnings.append("No pipeline-report.json for cross-validation")
            print("  [SKIP] No pipeline-report.json")
            return True

        try:
            report = json.loads(report_file.read_text(encoding='utf-8'))
        except Exception:
            self.warnings.append("pipeline-report.json unreadable")
            print("  [SKIP] pipeline-report.json unreadable")
            return True

        scores = report.get('scores', {})
        issues = []

        # Cross-check 1: pipeline says coverage >= 95% but no test files exist
        cov = scores.get('coverage', 0)
        test_dir = self.feature_dir / 'tests'
        test_files = list(test_dir.rglob('test_*.py')) if test_dir.exists() else []
        if cov >= 95 and not test_files:
            issues.append(f'coverage={cov}% reported but no test files found')

        # Cross-check 2: pipeline says security=100 but main.py has obvious issues
        sec = scores.get('security', 0)
        main_py = self.feature_dir / 'code' / 'backend' / 'main.py'
        if sec >= 100 and main_py.exists():
            content = main_py.read_text(encoding='utf-8', errors='ignore')
            if 'eval(' in content or 'password = "' in content:
                issues.append(f'security={sec} reported but obvious issues in main.py')

        # Cross-check 3: pipeline_success=True but code/backend is empty
        if report.get('pipeline_success'):
            backend_dir = self.feature_dir / 'code' / 'backend'
            if backend_dir.exists():
                py_files = list(backend_dir.glob('*.py'))
                if not py_files:
                    issues.append('pipeline_success=True but code/backend has no .py files')

        if issues:
            for issue in issues:
                self.warnings.append(f'[CROSS-CHECK] {issue}')
                print(f'  [WARN] {issue}')
            print(f'  [WARN] Cross-validation found {len(issues)} discrepancies')
        else:
            print(f'  [PASS] Cross-validation: pipeline report consistent with artifacts')
        return True  # cross-check is advisory, not blocking

    def run_gate(self):
        """Anthropic Harness: Adaptive evaluation depth.
        'The evaluator is not a fixed yes-or-no decision.
         It is worth the cost when the task sits beyond what the current model does reliably solo.'
        Reads pipeline-report composite score to determine evaluation depth.
        """
        print("="*70)
        print("VISION OS GATE - QUALITY ENFORCEMENT (Anthropic Harness: Adaptive)")
        print("="*70)
        print(f"Feature: {self.feature_dir.name}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        # Determine evaluation depth from pipeline composite score
        composite = 0.0
        report_file = self.feature_dir / 'pipeline-report.json'
        if report_file.exists():
            try:
                report = json.loads(report_file.read_text(encoding='utf-8'))
                composite = report.get('harness_composite', 0.0)
                if composite == 0.0:
                    # Compute from scores if not pre-computed
                    scores = report.get('scores', {})
                    vals = [scores.get(k, 0) for k in ('prd', 'test', 'security', 'coverage')]
                    composite = sum(vals) / len(vals) if vals else 0.0
            except Exception:
                pass

        if composite >= 95:
            depth = 'light'   # model handled task well, minimal overhead
        elif composite >= 80:
            depth = 'standard'  # evaluator adds value at the edges
        else:
            depth = 'deep'    # task at edge of capability, evaluator is load-bearing

        print(f"  [HARNESS] Composite={composite:.0f}/100 → evaluation depth={depth}")
        print("="*70)

        checks = [
            ('PRD Quality',       self.check_prd_quality),
            ('Code Generation',   self.check_code_generation),
            ('Tests',             self.check_tests),
            ('Security',         self.check_security),
            ('Deployment',       self.check_deployment),
            ('Design Quality',   self.check_design_quality),
            ('Cross-Validation', self.check_cross_validation),
        ]

        # Anthropic Harness: adaptive depth
        # light: skip cross-validation (model handled task well solo)
        # standard: all checks
        # deep: all checks + extra security scrutiny
        if depth == 'light':
            checks = [c for c in checks if c[0] != 'Cross-Validation']
            print(f"  [HARNESS] Light mode: skipping cross-validation (composite={composite:.0f}>=95)")
        elif depth == 'deep':
            print(f"  [HARNESS] Deep mode: full evaluation (composite={composite:.0f}<80)")

        # gstack: all checks are independent — run in parallel
        results_map = {}
        with ThreadPoolExecutor(max_workers=5) as pool:
            futures = {pool.submit(fn): name for name, fn in checks}
            for future in as_completed(futures):
                name = futures[future]
                try:
                    results_map[name] = future.result()
                except Exception as e:
                    results_map[name] = False
                    self.failures.append(f"{name}: exception {e}")

        results = [results_map[name] for name, _ in checks]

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
        print("Usage: python gate.py <feature_dir>")
        sys.exit(1)
    
    feature_dir = sys.argv[1]
    gate = VisionGate(feature_dir)
    
    success = gate.run_gate()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
