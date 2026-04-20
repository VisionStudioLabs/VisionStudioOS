#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.coverage-drill -- 커버리지 미달 함수 구체적 피드백.
Layer 2 루프: 95% 미달 시 어떤 함수/엔드포인트가 미커버인지 드릴다운.
gate_pass=False -> 파이프라인이 stage7 재실행 트리거.
"""
import json, re, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _extract_uncovered_functions(main_py: str) -> list:
    """main.py에서 테스트되지 않을 가능성이 높은 함수/엔드포인트 추출."""
    uncovered = []
    # 엔드포인트 추출
    for m in re.finditer(r'@app\.(get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)["\']', main_py):
        uncovered.append({'type': 'endpoint', 'name': f'{m.group(1).upper()} {m.group(2)}'})
    # 함수 추출 (def로 시작하는 것)
    for m in re.finditer(r'^def\s+(\w+)\s*\(', main_py, re.MULTILINE):
        name = m.group(1)
        if not name.startswith('_'):
            uncovered.append({'type': 'function', 'name': name})
    return uncovered


def _check_test_coverage(feature_dir: Path) -> dict:
    """실제 pytest --cov 실행으로 커버리지 측정."""
    tests_dir = feature_dir / 'tests'
    backend_dir = feature_dir / 'code' / 'backend'
    if not tests_dir.exists() or not backend_dir.exists():
        return {'coverage': 0, 'missing_lines': [], 'error': 'No tests or backend'}

    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pytest', str(tests_dir),
             f'--cov={backend_dir}', '--cov-report=term-missing', '-q', '--tb=no'],
            capture_output=True, text=True, encoding='utf-8', errors='replace',
            cwd=str(ROOT), timeout=60
        )
        output = result.stdout + result.stderr

        # 커버리지 파싱
        cov_match = re.search(r'TOTAL\s+\d+\s+\d+\s+(\d+)%', output)
        coverage = int(cov_match.group(1)) if cov_match else 0

        # 미커버 라인 파싱
        missing = []
        for line in output.splitlines():
            m = re.search(r'(\w+\.py)\s+\d+\s+\d+\s+\d+%\s+([\d,\s-]+)', line)
            if m and int(re.search(r'\d+', line.split()[-1].replace('%', '')).group()) < 95:
                missing.append({'file': m.group(1), 'missing_lines': m.group(2).strip()})

        return {'coverage': coverage, 'missing_lines': missing[:10], 'raw': output[:500]}
    except Exception as e:
        return {'coverage': 0, 'missing_lines': [], 'error': str(e)}


def run(feature_dir: Path) -> dict:
    main_py = _load(feature_dir / 'code' / 'backend' / 'main.py')
    pipe_report = {}
    pr = feature_dir / 'pipeline-report.json'
    if pr.exists():
        try:
            pipe_report = json.loads(pr.read_text(encoding='utf-8', errors='replace'))
        except Exception:
            pass

    # 파이프라인 리포트에서 커버리지 확인
    reported_coverage = pipe_report.get('scores', {}).get('coverage', 0)

    # 실제 드릴다운
    drill = _check_test_coverage(feature_dir)
    actual_coverage = drill.get('coverage', reported_coverage)

    # 미커버 함수 목록
    uncovered_funcs = _extract_uncovered_functions(main_py) if main_py else []

    # 개선 제안 생성
    suggestions = []
    if actual_coverage < 95:
        gap = 95 - actual_coverage
        suggestions.append(f'Coverage {actual_coverage}% < 95% target. Need +{gap}pp.')
        for item in drill.get('missing_lines', [])[:5]:
            suggestions.append(f'  Add tests for {item["file"]} lines: {item["missing_lines"][:50]}')
        # 미커버 엔드포인트 우선순위
        endpoints = [f for f in uncovered_funcs if f['type'] == 'endpoint']
        if endpoints:
            suggestions.append(f'Priority: test these {len(endpoints)} endpoints first:')
            for ep in endpoints[:5]:
                suggestions.append(f'  - {ep["name"]}')

    gate_pass = actual_coverage >= 95
    report = {
        'gate_pass':          gate_pass,
        'coverage':           actual_coverage,
        'reported_coverage':  reported_coverage,
        'target':             95,
        'gap':                max(0, 95 - actual_coverage),
        'missing_lines':      drill.get('missing_lines', []),
        'uncovered_functions': len(uncovered_funcs),
        'suggestions':        suggestions,
        'timestamp':          datetime.now().isoformat(),
    }
    (feature_dir / 'verify-coverage-drill.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    gate = '[PASS]' if r['gate_pass'] else '[FAIL]'
    print(f'Coverage Drill: {gate} | Coverage: {r["coverage"]}% | Gap: {r["gap"]}pp')
    for s in r['suggestions'][:5]: print(f'  {s}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
