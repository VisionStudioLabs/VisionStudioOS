#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
refactor.complexity -- 복잡도 높은 함수 자동 감지 + 리팩토링 제안.
Cyclomatic complexity > 10 인 함수를 찾아 분리 방법 제안.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _calc_complexity(func_body: str) -> int:
    """간단한 cyclomatic complexity 계산 (분기점 수 + 1)."""
    branches = len(re.findall(r'\b(if|elif|for|while|except|and|or)\b', func_body))
    return branches + 1


def _analyze_functions(code: str) -> list:
    issues = []
    # 함수 추출
    func_pattern = re.compile(r'^(def\s+\w+[^:]+:)(.*?)(?=^def\s|\Z)', re.MULTILINE | re.DOTALL)
    for m in func_pattern.finditer(code):
        sig = m.group(1).strip()
        body = m.group(2)
        name_m = re.search(r'def\s+(\w+)', sig)
        if not name_m: continue
        name = name_m.group(1)
        complexity = _calc_complexity(body)
        lines = len(body.splitlines())

        if complexity > 10:
            issues.append({
                'type': 'HIGH_COMPLEXITY',
                'severity': 'HIGH',
                'function': name,
                'complexity': complexity,
                'lines': lines,
                'fix': f'Split {name}() (complexity={complexity}) into smaller functions',
            })
        elif lines > 50:
            issues.append({
                'type': 'LONG_FUNCTION',
                'severity': 'MEDIUM',
                'function': name,
                'complexity': complexity,
                'lines': lines,
                'fix': f'Split {name}() ({lines} lines) into 2-3 focused functions',
            })

    return sorted(issues, key=lambda x: -x['complexity'])[:10]


def run(feature_dir: Path) -> dict:
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if not main_py.exists():
        return {'gate_pass': True, 'issues': [], 'complexity_score': 100,
                'note': 'No code yet', 'timestamp': datetime.now().isoformat()}

    code = main_py.read_text(encoding='utf-8', errors='replace')
    issues = _analyze_functions(code)
    high = sum(1 for i in issues if i['severity'] == 'HIGH')
    score = max(0, 100 - high * 15 - len(issues) * 5)

    report = {
        'gate_pass':       True,  # 고도화 제안, 차단 안 함
        'issues':          issues,
        'issue_count':     len(issues),
        'high_complexity': high,
        'complexity_score': score,
        'timestamp':       datetime.now().isoformat(),
    }
    (feature_dir / 'refactor-complexity.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Complexity: [PASS] | Score: {r["complexity_score"]}/100 | High: {r["high_complexity"]}')
    for i in r['issues'][:5]:
        print(f'  [{i["severity"]}] {i["function"]}() complexity={i["complexity"]}: {i["fix"][:60]}')
    sys.exit(0)

if __name__ == '__main__': main()
