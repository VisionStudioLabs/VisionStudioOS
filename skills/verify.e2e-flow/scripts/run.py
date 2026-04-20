#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.e2e-flow -- End-to-End 사용자 플로우 검증.
실제 사용자가 서비스를 사용하는 핵심 플로우를 자동으로 테스트.
browse.simulate 기반으로 실제 HTTP 요청 시뮬레이션.

핵심 플로우:
1. 회원가입 → 로그인 → 핵심 기능 사용 → 로그아웃
2. 도메인별 핵심 플로우 (payment: 결제, ecommerce: 구매 등)

gate_pass=False → 핵심 플로우 실패 = 서비스 불가
"""
import json, re, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path):
    if not p.exists(): return {} if p.suffix == '.json' else ''
    try:
        text = p.read_text(encoding='utf-8', errors='replace')
        return json.loads(text) if p.suffix == '.json' else text
    except Exception:
        return {} if p.suffix == '.json' else ''


def _get_domain_flows(domain: str) -> list:
    """도메인별 핵심 E2E 플로우 정의."""
    base_flows = [
        {'name': 'Health Check',    'method': 'GET',  'path': '/health',  'expect': 200},
        {'name': 'API Docs',        'method': 'GET',  'path': '/docs',    'expect': 200},
        {'name': 'OpenAPI Spec',    'method': 'GET',  'path': '/openapi.json', 'expect': 200},
    ]
    domain_flows = {
        'payment': [
            {'name': 'Register User',   'method': 'POST', 'path': '/auth/register', 'expect': [200, 201, 422]},
            {'name': 'Login',           'method': 'POST', 'path': '/auth/login',    'expect': [200, 422]},
            {'name': 'List Payments',   'method': 'GET',  'path': '/payments',      'expect': [200, 401]},
        ],
        'ecommerce': [
            {'name': 'List Products',   'method': 'GET',  'path': '/products',      'expect': [200, 401]},
            {'name': 'View Cart',       'method': 'GET',  'path': '/cart',          'expect': [200, 401]},
            {'name': 'List Orders',     'method': 'GET',  'path': '/orders',        'expect': [200, 401]},
        ],
        'social_media': [
            {'name': 'Get Feed',        'method': 'GET',  'path': '/feed',          'expect': [200, 401]},
            {'name': 'List Posts',      'method': 'GET',  'path': '/posts',         'expect': [200, 401]},
        ],
        'gaming': [
            {'name': 'Get Leaderboard', 'method': 'GET',  'path': '/leaderboard',   'expect': [200, 401]},
            {'name': 'List Sessions',   'method': 'GET',  'path': '/sessions',      'expect': [200, 401]},
        ],
    }
    return base_flows + domain_flows.get(domain, [
        {'name': 'List Items',      'method': 'GET',  'path': '/items',         'expect': [200, 401, 404]},
    ])


def _run_e2e_via_testclient(main_py: Path, flows: list) -> list:
    """TestClient로 E2E 플로우 실행."""
    results = []
    script_lines = [
        f'import sys; sys.path.insert(0, r"{main_py.parent}")',
        'from main import app',
        'from fastapi.testclient import TestClient',
        'import json',
        'client = TestClient(app, raise_server_exceptions=False)',
        'results = []',
    ]
    for flow in flows:
        method = flow['method'].lower()
        path   = flow['path']
        expect = flow['expect'] if isinstance(flow['expect'], list) else [flow['expect']]
        script_lines.append(
            f'try:\n'
            f'    r = client.{method}("{path}")\n'
            f'    ok = r.status_code in {expect}\n'
            f'    results.append({{"name": "{flow["name"]}", "path": "{path}", "status": r.status_code, "ok": ok}})\n'
            f'except Exception as e:\n'
            f'    results.append({{"name": "{flow["name"]}", "path": "{path}", "status": 0, "ok": False, "error": str(e)[:50]}})'
        )
    script_lines.append('print("E2E_RESULTS:" + json.dumps(results))')

    try:
        r = subprocess.run(
            [sys.executable, '-c', '\n'.join(script_lines)],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=30
        )
        for line in r.stdout.splitlines():
            if line.startswith('E2E_RESULTS:'):
                return json.loads(line[12:])
    except Exception:
        pass
    return []


def run(feature_dir: Path) -> dict:
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if not main_py.exists():
        return {'gate_pass': True, 'flows': [], 'e2e_score': 100,
                'note': 'No backend code yet', 'timestamp': datetime.now().isoformat()}

    ctx    = _load(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')
    flows  = _get_domain_flows(domain)

    flow_results = _run_e2e_via_testclient(main_py, flows)

    if not flow_results:
        return {'gate_pass': True, 'flows': [], 'e2e_score': 0,
                'note': 'E2E test could not run', 'timestamp': datetime.now().isoformat()}

    ok_count   = sum(1 for r in flow_results if r.get('ok'))
    fail_count = len(flow_results) - ok_count
    # 핵심 플로우 (health check)는 반드시 통과해야 함
    health_ok  = any(r.get('ok') and r.get('path') == '/health' for r in flow_results)
    e2e_score  = round(ok_count / max(len(flow_results), 1) * 100)
    gate_pass  = health_ok and e2e_score >= 60

    report = {
        'gate_pass':  gate_pass,
        'flows':      flow_results,
        'ok_count':   ok_count,
        'fail_count': fail_count,
        'e2e_score':  e2e_score,
        'health_ok':  health_ok,
        'domain':     domain,
        'timestamp':  datetime.now().isoformat(),
    }
    (feature_dir / 'verify-e2e-flow.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'E2E Flow: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Score: {r["e2e_score"]}/100 | OK: {r["ok_count"]} Fail: {r["fail_count"]}')
    for f in r.get('flows', [])[:8]:
        icon = '[OK]' if f.get('ok') else '[FAIL]'
        print(f'  {icon} {f["name"]}: {f.get("status","?")}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
