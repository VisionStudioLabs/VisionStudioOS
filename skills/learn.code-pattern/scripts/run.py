#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
learn.code-pattern -- 도메인별 코드 패턴 학습.
Layer 3: 성공한 코드에서 도메인별 베스트 프랙티스를 추출해 저장.
다음 feature 생성 시 자동으로 이 패턴이 적용됨.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
KNOWLEDGE_FILE = ROOT / '.vision' / 'learn' / 'knowledge.json'


def _load(p: Path) -> dict:
    if not p.exists(): return {}
    try: return json.loads(p.read_text(encoding='utf-8', errors='replace'))
    except Exception: return {}


def _extract_code_patterns(code: str, domain: str) -> dict:
    """성공한 코드에서 재사용 가능한 패턴 추출."""
    patterns = {}

    # 미들웨어 패턴
    middlewares = re.findall(r'app\.add_middleware\((\w+)', code)
    if middlewares:
        patterns['middlewares'] = list(set(middlewares))

    # 의존성 주입 패턴
    deps = list(set(re.findall(r'Depends\((\w+)\)', code)))
    if deps:
        patterns['dependency_injection'] = deps[:5]

    # 에러 처리 패턴
    if 'HTTPException' in code:
        patterns['error_handling'] = 'HTTPException with status_code and detail'

    # 인증 패턴
    if 'oauth2_scheme' in code or 'OAuth2PasswordBearer' in code:
        patterns['auth_pattern'] = 'OAuth2PasswordBearer'
    elif 'jwt' in code.lower():
        patterns['auth_pattern'] = 'JWT Bearer token'

    # 캐싱 패턴
    if 'redis' in code.lower() or 'cache' in code.lower():
        patterns['caching'] = 'Redis caching'

    # 페이지네이션 패턴
    if 'skip' in code and 'limit' in code:
        patterns['pagination'] = 'skip/limit pagination'
    elif 'page' in code and 'per_page' in code:
        patterns['pagination'] = 'page/per_page pagination'

    # 도메인별 특화 패턴
    domain_specific = {
        'payment':      ['idempotency', 'stripe', 'webhook', 'refund'],
        'ecommerce':    ['cart', 'inventory', 'order', 'checkout'],
        'social_media': ['feed', 'follow', 'like', 'notification'],
        'gaming':       ['session', 'matchmaking', 'leaderboard', 'score'],
    }
    if domain in domain_specific:
        found = [kw for kw in domain_specific[domain] if kw in code.lower()]
        if found:
            patterns[f'{domain}_patterns'] = found

    return patterns


def run(feature_dir: Path) -> dict:
    pipe_report = _load(feature_dir / 'pipeline-report.json')
    if not pipe_report.get('pipeline_success'):
        return {'gate_pass': True, 'patterns_added': 0,
                'note': 'Pipeline not successful', 'timestamp': datetime.now().isoformat()}

    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if not main_py.exists():
        return {'gate_pass': True, 'patterns_added': 0,
                'note': 'No code', 'timestamp': datetime.now().isoformat()}

    code = main_py.read_text(encoding='utf-8', errors='replace')
    ctx  = _load(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')

    patterns = _extract_code_patterns(code, domain)
    if not patterns:
        return {'gate_pass': True, 'patterns_added': 0,
                'note': 'No patterns found', 'timestamp': datetime.now().isoformat()}

    # knowledge.json에 저장
    kd = _load(KNOWLEDGE_FILE)
    dp = kd.setdefault('patterns', {}).setdefault(domain, {})
    code_patterns = dp.setdefault('code_patterns', {})

    added = 0
    for key, value in patterns.items():
        if key not in code_patterns:
            code_patterns[key] = value
            added += 1
        elif isinstance(value, list) and isinstance(code_patterns[key], list):
            # 리스트는 병합
            new_items = [v for v in value if v not in code_patterns[key]]
            code_patterns[key].extend(new_items)
            added += len(new_items)

    # 성공 점수 기반 패턴 신뢰도
    scores = pipe_report.get('scores', {})
    dp['pattern_confidence'] = {
        'security': scores.get('security', 0),
        'coverage': scores.get('coverage', 0),
        'performance': scores.get('performance', 0),
        'last_updated': datetime.now().isoformat(),
    }

    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')

    report = {
        'gate_pass':      True,
        'patterns_added': added,
        'domain':         domain,
        'patterns':       patterns,
        'timestamp':      datetime.now().isoformat(),
    }
    (feature_dir / 'learn-code-pattern.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Code Pattern: [PASS] | Added: {r["patterns_added"]} | Domain: {r.get("domain","?")}')
    for k, v in list(r.get('patterns', {}).items())[:5]:
        print(f'  [{k}]: {str(v)[:60]}')
    sys.exit(0)

if __name__ == '__main__': main()
