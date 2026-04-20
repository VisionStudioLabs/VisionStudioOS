#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.api-contract -- OpenAPI spec vs 실제 코드 일관성 검증.
Layer 2: openapi.json에 명시된 엔드포인트가 실제 코드에 구현됐는지 검증.
gate_pass=False -> stage11 재실행 트리거.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def run(feature_dir: Path) -> dict:
    openapi_file = feature_dir / 'openapi.json'
    main_py = _load(feature_dir / 'code' / 'backend' / 'main.py')

    if not openapi_file.exists():
        return {'gate_pass': True, 'gaps': [], 'note': 'No openapi.json yet',
                'timestamp': datetime.now().isoformat()}

    try:
        spec = json.loads(openapi_file.read_text(encoding='utf-8', errors='replace'))
    except Exception:
        return {'gate_pass': True, 'gaps': [], 'note': 'openapi.json unreadable',
                'timestamp': datetime.now().isoformat()}

    gaps = []
    paths = spec.get('paths', {})

    for path, methods in paths.items():
        for method in methods:
            if method.lower() in ('get', 'post', 'put', 'delete', 'patch'):
                # 경로 변수 제거
                clean = re.sub(r'\{[^}]+\}', '', path).rstrip('/')
                if clean and clean not in main_py:
                    gaps.append({
                        'type': 'SPEC_NOT_IMPLEMENTED',
                        'severity': 'HIGH',
                        'endpoint': f'{method.upper()} {path}',
                        'fix': f'Implement {method.upper()} {path} in main.py',
                    })

    # 반대 방향: 코드에 있는데 spec에 없는 것
    code_endpoints = re.findall(r'@app\.(get|post|put|delete)\s*\(\s*["\']([^"\']+)["\']', main_py)
    for method, ep_path in code_endpoints:
        if ep_path not in paths and ep_path not in ('/health', '/metrics', '/docs', '/openapi.json'):
            gaps.append({
                'type': 'CODE_NOT_IN_SPEC',
                'severity': 'MEDIUM',
                'endpoint': f'{method.upper()} {ep_path}',
                'fix': f'Add {method.upper()} {ep_path} to OpenAPI spec',
            })

    critical = sum(1 for g in gaps if g['severity'] == 'CRITICAL')
    high     = sum(1 for g in gaps if g['severity'] == 'HIGH')
    score    = max(0, 100 - critical * 30 - high * 10 - len(gaps) * 3)

    report = {
        'gate_pass':       critical == 0 and high <= 1,
        'gaps':            gaps,
        'gap_count':       len(gaps),
        'spec_endpoints':  len(paths),
        'contract_score':  score,
        'timestamp':       datetime.now().isoformat(),
    }
    (feature_dir / 'verify-api-contract.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'API Contract: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Score: {r["contract_score"]}/100 | Gaps: {r["gap_count"]}')
    for g in r['gaps'][:5]: print(f'  [{g["severity"]}] {g["endpoint"]}: {g["fix"][:60]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
