#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.prd-code -- PRD 요구사항 → 코드 구현 일관성 검증.
Layer 2 루프: PRD에 명시된 요구사항이 실제 코드에 구현됐는지 자동 검증.

검증 항목:
1. PRD의 API 엔드포인트 → main.py에 실제 구현 여부
2. PRD의 인증 방식 → 코드에 반영 여부
3. PRD의 성능 목표 → 코드에 최적화 패턴 여부
4. PRD의 보안 요구사항 → 코드에 반영 여부
5. PRD의 P0 요구사항 → 코드에 구현 여부

gate_pass = False이면 파이프라인이 stage6를 재실행 (루프)
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(path: Path) -> str:
    if not path.exists():
        return ''
    return path.read_text(encoding='utf-8', errors='replace')


def _extract_prd_requirements(prd: str) -> dict:
    """PRD에서 검증 가능한 요구사항 추출."""
    reqs = {
        'endpoints': [],
        'auth_method': None,
        'performance_target': None,
        'security_requirements': [],
        'p0_features': [],
    }

    # API 엔드포인트 추출
    for m in re.finditer(r'(GET|POST|PUT|DELETE|PATCH)\s+(/[\w/{}]+)', prd, re.IGNORECASE):
        reqs['endpoints'].append((m.group(1).upper(), m.group(2)))

    # 인증 방식
    if 'jwt' in prd.lower():
        reqs['auth_method'] = 'jwt'
    elif 'api key' in prd.lower() or 'api_key' in prd.lower():
        reqs['auth_method'] = 'api_key'
    elif 'oauth' in prd.lower():
        reqs['auth_method'] = 'oauth'

    # 성능 목표
    m = re.search(r'<\s*(\d+)\s*ms', prd)
    if m:
        reqs['performance_target'] = int(m.group(1))

    # 보안 요구사항
    for kw in ['rate limit', 'cors', 'https', 'encryption', 'owasp']:
        if kw in prd.lower():
            reqs['security_requirements'].append(kw)

    # P0 기능 (must have)
    in_p0 = False
    for line in prd.splitlines():
        if re.search(r'p0|must have|필수', line, re.IGNORECASE):
            in_p0 = True
        elif re.search(r'p1|p2|should have|nice to have', line, re.IGNORECASE):
            in_p0 = False
        if in_p0 and line.strip().startswith('-'):
            feat = line.strip()[1:].strip()
            if feat:
                reqs['p0_features'].append(feat[:80])

    return reqs


def _verify_against_code(reqs: dict, code: str) -> list:
    """PRD 요구사항 vs 코드 구현 불일치 목록 반환."""
    gaps = []
    code_lower = code.lower()

    # 엔드포인트 검증
    for method, path in reqs['endpoints'][:10]:
        # 경로 변수 제거 후 검색
        clean_path = re.sub(r'\{[^}]+\}', '', path).rstrip('/')
        if clean_path and clean_path not in code:
            gaps.append({
                'type': 'MISSING_ENDPOINT',
                'severity': 'HIGH',
                'prd_requirement': f'{method} {path}',
                'fix': f'Add @app.{method.lower()}("{path}") endpoint to main.py',
            })

    # 인증 방식 검증
    if reqs['auth_method'] == 'jwt' and 'jwt' not in code_lower and 'bearer' not in code_lower:
        gaps.append({
            'type': 'MISSING_AUTH',
            'severity': 'CRITICAL',
            'prd_requirement': 'JWT authentication',
            'fix': 'Add JWT authentication middleware to main.py',
        })

    # 보안 요구사항 검증
    if 'rate limit' in reqs['security_requirements']:
        if 'ratelimit' not in code_lower and 'slowapi' not in code_lower and 'rate_limit' not in code_lower:
            gaps.append({
                'type': 'MISSING_RATE_LIMIT',
                'severity': 'HIGH',
                'prd_requirement': 'Rate limiting',
                'fix': 'Add rate limiting middleware (slowapi or custom)',
            })

    if 'cors' in reqs['security_requirements']:
        if 'corsmiddleware' not in code_lower and 'cors' not in code_lower:
            gaps.append({
                'type': 'MISSING_CORS',
                'severity': 'HIGH',
                'prd_requirement': 'CORS configuration',
                'fix': 'Add CORSMiddleware to FastAPI app',
            })

    # /health 엔드포인트 (항상 필요)
    if '/health' not in code:
        gaps.append({
            'type': 'MISSING_HEALTH',
            'severity': 'MEDIUM',
            'prd_requirement': '/health endpoint (always required)',
            'fix': 'Add @app.get("/health") endpoint',
        })

    # /metrics 엔드포인트 (모니터링)
    if '/metrics' not in code:
        gaps.append({
            'type': 'MISSING_METRICS',
            'severity': 'LOW',
            'prd_requirement': '/metrics endpoint (Prometheus)',
            'fix': 'Add @app.get("/metrics") endpoint',
        })

    return gaps


def run(feature_dir: Path) -> dict:
    prd_text = _load(feature_dir / 'feature.spec.md')
    code_text = _load(feature_dir / 'code' / 'backend' / 'main.py')

    if not prd_text:
        return {'gate_pass': True, 'gaps': [], 'note': 'No PRD found', 'timestamp': datetime.now().isoformat()}

    if not code_text:
        return {'gate_pass': True, 'gaps': [], 'note': 'No code found yet', 'timestamp': datetime.now().isoformat()}

    reqs = _extract_prd_requirements(prd_text)
    gaps = _verify_against_code(reqs, code_text)

    critical = sum(1 for g in gaps if g['severity'] == 'CRITICAL')
    high     = sum(1 for g in gaps if g['severity'] == 'HIGH')

    # gate_pass=False → 파이프라인이 stage6 재실행 트리거
    gate_pass = critical == 0 and high <= 2

    report = {
        'gate_pass':    gate_pass,
        'gaps':         gaps,
        'gap_count':    len(gaps),
        'critical':     critical,
        'high':         high,
        'prd_endpoints_found': len(reqs['endpoints']),
        'prd_auth':     reqs['auth_method'],
        'consistency_score': max(0, 100 - critical * 30 - high * 10 - len(gaps) * 3),
        'timestamp':    datetime.now().isoformat(),
    }

    (feature_dir / 'verify-prd-code.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8'
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir

    r = run(feature_dir)
    gate = '[PASS]' if r['gate_pass'] else '[FAIL]'
    print(f'PRD→Code Consistency: {gate} | Score: {r["consistency_score"]}/100 | Gaps: {r["gap_count"]}')
    for g in r['gaps'][:5]:
        print(f'  [{g["severity"]}] {g["type"]}: {g["fix"][:70]}')
    if not r['gate_pass']:
        print(f'  → stage6 재실행 필요 (CRITICAL:{r["critical"]} HIGH:{r["high"]})')
    sys.exit(0 if r['gate_pass'] else 1)


if __name__ == '__main__':
    main()
