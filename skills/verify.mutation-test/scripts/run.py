#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.mutation-test -- 테스트 품질 검증 (뮤테이션 테스트).
"테스트가 실제로 버그를 잡는가?" 를 검증.
테스트 커버리지 95%는 코드가 실행됐다는 것만 보장.
뮤테이션 테스트는 테스트가 실제로 의미있는지 검증.

방법: 코드에 작은 변경(뮤테이션)을 가하고 테스트가 실패하는지 확인.
테스트가 뮤테이션을 잡지 못하면 = 테스트가 의미없음.

Vision OS 방식: 실제 mutmut 없이 정적 분석으로 테스트 품질 추정.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _analyze_test_quality(test_code: str, main_code: str) -> dict:
    """테스트 코드 품질 정적 분석."""
    issues = []
    score = 100

    if not test_code:
        return {'score': 0, 'issues': [{'type': 'NO_TESTS', 'severity': 'CRITICAL',
                                         'fix': 'No test files found'}], 'grade': 'F'}

    # 1. assert 없는 테스트 함수 감지 (가장 흔한 문제)
    test_funcs = re.findall(r'def\s+(test_\w+)\s*\([^)]*\):(.*?)(?=def\s+test_|\Z)',
                            test_code, re.DOTALL)
    no_assert = []
    for name, body in test_funcs:
        if 'assert' not in body and 'assertEqual' not in body and 'assertTrue' not in body:
            no_assert.append(name)

    if no_assert:
        score -= len(no_assert) * 15
        issues.append({
            'type': 'TEST_WITHOUT_ASSERT',
            'severity': 'CRITICAL',
            'functions': no_assert[:5],
            'fix': f'{len(no_assert)} test(s) have no assertions -- they always pass regardless of code',
        })

    # 2. 경계값 테스트 없음 (0, -1, None, empty string)
    has_boundary = any(v in test_code for v in ['None', '""', "''", '0,', '-1', '[]', '{}'])
    if not has_boundary:
        score -= 10
        issues.append({
            'type': 'NO_BOUNDARY_TESTS',
            'severity': 'HIGH',
            'fix': 'Add boundary value tests: None, empty string, 0, -1, empty list',
        })

    # 3. 에러 케이스 테스트 없음
    has_error_test = 'pytest.raises' in test_code or 'assertRaises' in test_code or '4' in test_code
    if not has_error_test:
        score -= 10
        issues.append({
            'type': 'NO_ERROR_CASE_TESTS',
            'severity': 'HIGH',
            'fix': 'Add error case tests: pytest.raises(HTTPException) for invalid inputs',
        })

    # 4. 하드코딩된 테스트 데이터 (취약한 테스트)
    hardcoded = re.findall(r'assert\s+\w+\s*==\s*["\'][^"\']{20,}["\']', test_code)
    if len(hardcoded) > 3:
        score -= 5
        issues.append({
            'type': 'HARDCODED_TEST_DATA',
            'severity': 'LOW',
            'fix': 'Use factories or fixtures instead of hardcoded test data',
        })

    # 5. 테스트 격리 없음 (공유 상태)
    if 'global' in test_code and 'fixture' not in test_code:
        score -= 10
        issues.append({
            'type': 'SHARED_STATE',
            'severity': 'HIGH',
            'fix': 'Use pytest fixtures with scope="function" to isolate tests',
        })

    # 6. 뮤테이션 생존율 추정 (정적)
    # 조건문 수 vs assert 수 비율
    conditions = len(re.findall(r'\b(if|elif|for|while)\b', main_code))
    asserts = len(re.findall(r'\bassert\b', test_code))
    mutation_survival = max(0, 100 - (asserts / max(conditions, 1)) * 100) if conditions > 0 else 50
    if mutation_survival > 40:
        score -= 15
        issues.append({
            'type': 'HIGH_MUTATION_SURVIVAL',
            'severity': 'HIGH',
            'estimated_survival': f'{mutation_survival:.0f}%',
            'fix': f'~{mutation_survival:.0f}% of mutations may survive -- add more specific assertions',
        })

    score = max(0, score)
    grade = 'A' if score >= 90 else ('B' if score >= 80 else ('C' if score >= 70 else ('D' if score >= 60 else 'F')))
    return {'score': score, 'issues': issues, 'grade': grade,
            'test_count': len(test_funcs), 'no_assert_count': len(no_assert),
            'mutation_survival_est': f'{mutation_survival:.0f}%'}


def run(feature_dir: Path) -> dict:
    tests_dir = feature_dir / 'tests'
    main_py   = feature_dir / 'code' / 'backend' / 'main.py'

    test_code = ''
    if tests_dir.exists():
        for tf in tests_dir.glob('test_*.py'):
            test_code += _load(tf) + '\n'

    main_code = _load(main_py)

    analysis = _analyze_test_quality(test_code, main_code)
    gate_pass = analysis['score'] >= 70 and analysis.get('no_assert_count', 0) == 0

    report = {
        'gate_pass':    gate_pass,
        'test_quality': analysis,
        'grade':        analysis['grade'],
        'score':        analysis['score'],
        'timestamp':    datetime.now().isoformat(),
    }
    (feature_dir / 'verify-mutation-test.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    tq = r['test_quality']
    print(f'Mutation Test: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Grade: {r["grade"]} | Score: {r["score"]}/100')
    print(f'  Tests: {tq.get("test_count",0)} | No-assert: {tq.get("no_assert_count",0)} | Mutation survival: {tq.get("mutation_survival_est","?")}')
    for i in tq.get('issues', [])[:5]:
        print(f'  [{i["severity"]}] {i["type"]}: {i["fix"][:70]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
