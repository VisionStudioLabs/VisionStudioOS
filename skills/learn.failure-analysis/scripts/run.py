#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
learn.failure-analysis -- 실패 원인 자동 분류 -> 예방 패턴 생성.
Layer 3: 파이프라인 실패를 분석해 knowledge.json에 예방 패턴 저장.
다음 feature에서 같은 실패 반복 방지.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
KNOWLEDGE_FILE = ROOT / '.vision' / 'learn' / 'knowledge.json'

# 알려진 실패 패턴 분류
_FAILURE_CATEGORIES = {
    'import_error':    ['ModuleNotFoundError', 'ImportError', 'No module named'],
    'auth_failure':    ['401', 'Unauthorized', 'JWT', 'token expired'],
    'db_error':        ['OperationalError', 'connection refused', 'DATABASE_URL'],
    'validation_error':['ValidationError', '422', 'field required'],
    'coverage_low':    ['coverage', 'FAIL', 'below 95'],
    'security_issue':  ['CRITICAL', 'hardcoded', 'injection', 'OWASP'],
    'design_slop':     ['AI Slop', 'gradient', 'glassmorphism'],
    'test_failure':    ['FAILED', 'AssertionError', 'test_'],
    'encoding_error':  ['UnicodeDecodeError', 'encoding', 'charmap'],
    'timeout':         ['timeout', 'TimeoutError', 'timed out'],
}


def _load(p: Path) -> dict:
    if not p.exists(): return {}
    try: return json.loads(p.read_text(encoding='utf-8', errors='replace'))
    except Exception: return {}


def _classify_failures(pipe_report: dict) -> dict:
    """파이프라인 리포트에서 실패 원인 분류."""
    failures = {}
    results = pipe_report.get('results', {})

    # 모든 스테이지 출력에서 실패 패턴 찾기
    all_output = json.dumps(results, ensure_ascii=False)

    for category, signals in _FAILURE_CATEGORIES.items():
        matched = [s for s in signals if s.lower() in all_output.lower()]
        if matched:
            failures[category] = matched

    return failures


def _generate_prevention_patterns(failures: dict, domain: str) -> list:
    """실패 원인 → 예방 패턴 생성."""
    patterns = []

    if 'import_error' in failures:
        patterns.append(f'[{domain}] Always check requirements.txt before pipeline')
    if 'auth_failure' in failures:
        patterns.append(f'[{domain}] Set JWT_SECRET_KEY env var before testing')
    if 'db_error' in failures:
        patterns.append(f'[{domain}] Use SQLite fallback for testing: sqlite:///./test.db')
    if 'coverage_low' in failures:
        patterns.append(f'[{domain}] Add tests for all endpoints before stage7')
    if 'security_issue' in failures:
        patterns.append(f'[{domain}] Never hardcode secrets -- use os.getenv()')
    if 'design_slop' in failures:
        patterns.append(f'[{domain}] Use OKLCH tokens, never gradient/glassmorphism')
    if 'encoding_error' in failures:
        patterns.append(f'[{domain}] Always use encoding="utf-8", errors="replace"')

    return patterns


def run(feature_dir: Path) -> dict:
    pipe_report = _load(feature_dir / 'pipeline-report.json')

    # 성공한 파이프라인은 분석 불필요
    if pipe_report.get('pipeline_success'):
        return {'gate_pass': True, 'failures': {}, 'patterns_added': 0,
                'note': 'Pipeline succeeded -- no failures to analyze',
                'timestamp': datetime.now().isoformat()}

    ctx = _load(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')

    failures = _classify_failures(pipe_report)
    if not failures:
        return {'gate_pass': True, 'failures': {}, 'patterns_added': 0,
                'note': 'No classifiable failures found',
                'timestamp': datetime.now().isoformat()}

    prevention_patterns = _generate_prevention_patterns(failures, domain)

    # knowledge.json에 예방 패턴 저장
    kd = _load(KNOWLEDGE_FILE)
    domain_patterns = kd.setdefault('patterns', {}).setdefault(domain, {})
    known_issues = domain_patterns.setdefault('known_issues', [])
    code_standards = domain_patterns.setdefault('code_standards', [])

    added = 0
    for pattern in prevention_patterns:
        if pattern not in code_standards:
            code_standards.append(pattern)
            added += 1

    # 실패 이력 저장
    failure_history = kd.setdefault('failure_history', [])
    failure_history.append({
        'timestamp': datetime.now().isoformat(),
        'feature': feature_dir.name,
        'domain': domain,
        'failures': failures,
        'patterns_added': added,
    })
    kd['failure_history'] = failure_history[-20:]  # 최근 20개

    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')

    report = {
        'gate_pass':      True,
        'failures':       failures,
        'failure_count':  len(failures),
        'patterns_added': added,
        'domain':         domain,
        'timestamp':      datetime.now().isoformat(),
    }
    (feature_dir / 'learn-failure-analysis.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Failure Analysis: [PASS] | Failures: {r["failure_count"]} | Patterns added: {r["patterns_added"]}')
    for cat, signals in r.get('failures', {}).items():
        print(f'  [{cat}]: {signals[:3]}')
    sys.exit(0)

if __name__ == '__main__': main()
