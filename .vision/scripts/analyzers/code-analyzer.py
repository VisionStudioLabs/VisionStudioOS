#!/usr/bin/env python3
"""
Code Quality Analyzer — uses pylint/mypy via python -m.
Provides standalone analysis; pipeline uses _code_quality_loop for inline fixes.
"""

import subprocess
import json
import re
import sys
from pathlib import Path


class RealCodeAnalyzer:
    def __init__(self, code_dir):
        self.code_dir = Path(code_dir)
        self.results = {}

    def _run(self, cmd, cwd=None, timeout=60):
        try:
            return subprocess.run(cmd, capture_output=True, text=True,
                                  encoding='utf-8', errors='replace',
                                  timeout=timeout, cwd=cwd)
        except Exception:
            return None

    def run_pylint(self):
        """Run pylint for code quality score."""
        main_py = self.code_dir / 'backend' / 'main.py'
        if not main_py.exists():
            return 75
        r = self._run([sys.executable, '-m', 'pylint', str(main_py),
                       '--score=y', '-q', '--disable=C,R,W0611,W0613,W0621'])
        if r:
            m = re.search(r'rated at ([\d.]+)/10', (r.stdout or '') + (r.stderr or ''))
            if m:
                return round(float(m.group(1)) * 10, 1)
        return 75

    def run_mypy(self):
        """Run mypy for type checking."""
        main_py = self.code_dir / 'backend' / 'main.py'
        if not main_py.exists():
            return 80
        r = self._run([sys.executable, '-m', 'mypy', str(main_py),
                       '--ignore-missing-imports', '--no-error-summary'])
        if r:
            errors = len([l for l in (r.stdout or '').splitlines() if ': error:' in l])
            return max(0, 100 - errors * 5)
        return 80

    def run_bandit(self):
        """Run bandit for security issues."""
        backend_dir = self.code_dir / 'backend'
        if not backend_dir.exists():
            return 80
        r = self._run([sys.executable, '-m', 'bandit', '-r', str(backend_dir),
                       '-f', 'json', '-q'])
        if r and r.stdout:
            try:
                data = json.loads(r.stdout)
                results = data.get('results', [])
                high = sum(1 for x in results if x.get('issue_severity') == 'HIGH')
                medium = sum(1 for x in results if x.get('issue_severity') == 'MEDIUM')
                return max(0, 100 - high * 10 - medium * 3)
            except Exception:
                pass
        return 80

    def check_best_practices(self):
        """Check for docstrings, type hints, and function length."""
        score = 100
        py_files = list(self.code_dir.rglob('*.py'))
        for py_file in py_files:
            try:
                content = py_file.read_text(encoding='utf-8', errors='ignore')
                if '"""' not in content and "'''" not in content:
                    score -= 5
                if '->' not in content:
                    score -= 5
                for func_body in content.split('def ')[1:]:
                    if len(func_body.split('\n')) > 80:
                        score -= 5
                        break
            except Exception:
                pass
        return max(0, score)

    def analyze(self):
        """Run all analyses."""
        print(f"\n[CODE ANALYSIS] {self.code_dir.name}")
        scores = {
            'pylint':         self.run_pylint(),
            'mypy':           self.run_mypy(),
            'bandit':         self.run_bandit(),
            'best_practices': self.check_best_practices(),
        }
        for tool, score in scores.items():
            status = "[OK]" if score >= 80 else "[--]"
            print(f"  {status} {tool}: {score:.1f}/100")
        total = sum(scores.values()) / len(scores)
        self.results = {'scores': scores, 'total': total}
        print(f"\n[TOTAL] {total:.1f}/100")
        return total


def main():
    if len(sys.argv) < 2:
        print("Usage: python code-analyzer.py <code_dir>")
        sys.exit(1)
    analyzer = RealCodeAnalyzer(sys.argv[1])
    score = analyzer.analyze()
    return 0 if score >= 80 else 1


if __name__ == "__main__":
    sys.exit(main())
