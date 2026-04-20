#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dev.devex-review -- Developer Experience Review.
gstack /plan-devex-review + /devex-review equivalent.

Plan mode: Reviews PRD/scaffold for DX quality BEFORE implementation.
Live mode: Actually tests onboarding flow AFTER implementation (TTHW measurement).

20 DX dimensions. Rates each 0-10. Generates friction map.
"""
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent

# ── DX 20개 차원 정의 ─────────────────────────────────────────────────────────
_DX_DIMENSIONS = {
    # Plan mode (PRD/scaffold 기반)
    'developer_personas':    {'weight': 8,  'mode': 'plan', 'desc': '개발자 페르소나 정의'},
    'tthw_target':           {'weight': 10, 'mode': 'plan', 'desc': 'TTHW 목표 명시 (Time To Hello World)'},
    'getting_started_steps': {'weight': 9,  'mode': 'plan', 'desc': '시작 가이드 단계별 문서화'},
    'error_messages':        {'weight': 8,  'mode': 'plan', 'desc': '에러 메시지 유용성'},
    'api_naming':            {'weight': 7,  'mode': 'plan', 'desc': 'API 명명 일관성'},
    'auth_friction':         {'weight': 9,  'mode': 'plan', 'desc': '인증 흐름 최소 마찰'},
    'copy_paste_examples':   {'weight': 8,  'mode': 'plan', 'desc': 'SDK/CLI 예제 복사-붙여넣기 가능'},
    'working_code_examples': {'weight': 9,  'mode': 'plan', 'desc': '실제 동작하는 코드 예제'},
    'competitive_tthw':      {'weight': 7,  'mode': 'plan', 'desc': '경쟁사 대비 TTHW 벤치마크'},
    'magical_moment':        {'weight': 8,  'mode': 'plan', 'desc': '개발자 "whoa" 순간 정의'},
    # Live mode (실제 코드 기반)
    'health_endpoint':       {'weight': 10, 'mode': 'live', 'desc': '/health 엔드포인트 존재'},
    'openapi_docs':          {'weight': 9,  'mode': 'live', 'desc': '/docs OpenAPI 문서 접근 가능'},
    'error_response_format': {'weight': 8,  'mode': 'live', 'desc': '에러 응답 형식 일관성'},
    'auth_endpoint':         {'weight': 9,  'mode': 'live', 'desc': '인증 엔드포인트 존재'},
    'example_requests':      {'weight': 8,  'mode': 'live', 'desc': '예제 요청 동작 확인'},
    'response_self_doc':     {'weight': 7,  'mode': 'live', 'desc': 'API 응답 자기 문서화'},
    'tthw_actual':           {'weight': 10, 'mode': 'live', 'desc': '실제 TTHW 측정 (초)'},
    'friction_points':       {'weight': 9,  'mode': 'live', 'desc': '마찰 포인트 수'},
    'boomerang_check':       {'weight': 8,  'mode': 'live', 'desc': '계획 vs 실제 TTHW 비교'},
    'dx_score_vs_plan':      {'weight': 7,  'mode': 'live', 'desc': 'plan-devex-review 점수 대비'},
}

# ── 경쟁사 TTHW 벤치마크 (도메인별) ──────────────────────────────────────────
_COMPETITOR_TTHW = {
    'payment':       {'stripe': 120, 'paypal': 300, 'target': 90},
    'ecommerce':     {'shopify': 180, 'woocommerce': 600, 'target': 120},
    'social_media':  {'twitter_api': 300, 'discord': 180, 'target': 150},
    'gaming':        {'unity': 600, 'unreal': 900, 'target': 300},
    'general':       {'twilio': 180, 'sendgrid': 120, 'target': 120},
}


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8', errors='replace'))
    except Exception:
        return {}


def _detect_domain(feature_dir: Path) -> str:
    name = feature_dir.name.lower()
    for domain, keys in [
        ('payment', ['payment', 'pay', 'stripe']),
        ('ecommerce', ['ecom', 'shop', 'cart']),
        ('social_media', ['social', 'sns', 'feed']),
        ('gaming', ['game', 'gaming']),
    ]:
        if any(k in name for k in keys):
            return domain
    return 'general'


def _plan_mode_review(feature_dir: Path) -> dict:
    """Plan mode: PRD + scaffold 기반 DX 리뷰."""
    prd = (feature_dir / 'feature.spec.md').read_text(encoding='utf-8', errors='replace') \
          if (feature_dir / 'feature.spec.md').exists() else ''
    scaffold = (feature_dir / 'dev.scaffold.md').read_text(encoding='utf-8', errors='replace') \
               if (feature_dir / 'dev.scaffold.md').exists() else ''
    combined = (prd + scaffold).lower()

    scores = {}
    issues = []

    # developer_personas
    has_persona = any(kw in combined for kw in ['developer', 'engineer', 'api user', 'sdk', 'persona'])
    scores['developer_personas'] = 8 if has_persona else 2
    if not has_persona:
        issues.append({'dim': 'developer_personas', 'score': 2,
                       'fix': 'PRD에 개발자 페르소나 추가: "이 API를 사용하는 개발자는 누구인가?"'})

    # tthw_target
    has_tthw = bool(re.search(r'(tthw|hello world|getting started|5\s*min|quick\s*start)', combined))
    scores['tthw_target'] = 9 if has_tthw else 1
    if not has_tthw:
        issues.append({'dim': 'tthw_target', 'score': 1,
                       'fix': 'TTHW 목표 명시: "개발자가 첫 API 호출까지 5분 이내"'})

    # getting_started_steps
    step_count = len(re.findall(r'^\s*\d+[\.\)]\s+', combined, re.MULTILINE))
    scores['getting_started_steps'] = min(10, step_count * 2) if step_count >= 3 else 3
    if step_count < 3:
        issues.append({'dim': 'getting_started_steps', 'score': 3,
                       'fix': '시작 가이드 단계 추가: 1.설치 2.인증 3.첫 API 호출 4.결과 확인'})

    # error_messages
    has_error_doc = any(kw in combined for kw in ['error', '422', '400', '401', 'exception'])
    scores['error_messages'] = 7 if has_error_doc else 2
    if not has_error_doc:
        issues.append({'dim': 'error_messages', 'score': 2,
                       'fix': '에러 응답 형식 문서화: {"error": "message", "code": "ERR_001", "fix": "..."}'})

    # api_naming
    has_rest = any(kw in combined for kw in ['get ', 'post ', 'put ', 'delete ', 'patch '])
    scores['api_naming'] = 8 if has_rest else 4

    # auth_friction
    has_auth = any(kw in combined for kw in ['jwt', 'api key', 'oauth', 'bearer', 'token'])
    scores['auth_friction'] = 7 if has_auth else 3
    if not has_auth:
        issues.append({'dim': 'auth_friction', 'score': 3,
                       'fix': '인증 방식 명시: API Key (가장 낮은 마찰) 또는 JWT'})

    # copy_paste_examples
    has_examples = bool(re.search(r'```|curl|requests\.|fetch\(', combined))
    scores['copy_paste_examples'] = 8 if has_examples else 1
    if not has_examples:
        issues.append({'dim': 'copy_paste_examples', 'score': 1,
                       'fix': '복사-붙여넣기 가능한 코드 예제 추가 (curl, Python, JS)'})

    # working_code_examples
    scores['working_code_examples'] = scores['copy_paste_examples']

    # competitive_tthw
    domain = _detect_domain(feature_dir)
    bench = _COMPETITOR_TTHW.get(domain, _COMPETITOR_TTHW['general'])
    scores['competitive_tthw'] = 6  # 기본값 (실제 측정 없음)
    issues.append({'dim': 'competitive_tthw', 'score': 6,
                   'fix': f'경쟁사 TTHW 벤치마크: {bench} | 목표: {bench["target"]}초'})

    # magical_moment
    has_magic = any(kw in combined for kw in ['whoa', 'magic', 'delight', 'wow', '핵심 가치', 'aha'])
    scores['magical_moment'] = 7 if has_magic else 2
    if not has_magic:
        issues.append({'dim': 'magical_moment', 'score': 2,
                       'fix': '"개발자가 처음 성공했을 때 느끼는 감동" 정의 필요'})

    return {'scores': scores, 'issues': issues, 'mode': 'plan'}


def _live_mode_review(feature_dir: Path) -> dict:
    """Live mode: 실제 코드 기반 DX 테스트."""
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    scores = {}
    issues = []
    tthw_seconds = None

    if not main_py.exists():
        return {'scores': {d: 0 for d in _DX_DIMENSIONS if _DX_DIMENSIONS[d]['mode'] == 'live'},
                'issues': [{'dim': 'all', 'score': 0, 'fix': 'No backend code found'}],
                'mode': 'live', 'tthw_seconds': None}

    content = main_py.read_text(encoding='utf-8', errors='replace')

    # health_endpoint
    has_health = '/health' in content
    scores['health_endpoint'] = 10 if has_health else 0
    if not has_health:
        issues.append({'dim': 'health_endpoint', 'score': 0,
                       'fix': '@app.get("/health") 엔드포인트 추가 필수'})

    # openapi_docs
    has_docs = '/docs' in content or 'openapi' in content.lower()
    scores['openapi_docs'] = 9 if has_docs else 3

    # error_response_format
    has_error_format = 'HTTPException' in content or 'JSONResponse' in content
    scores['error_response_format'] = 8 if has_error_format else 3
    if not has_error_format:
        issues.append({'dim': 'error_response_format', 'score': 3,
                       'fix': 'HTTPException + 일관된 에러 응답 형식 적용'})

    # auth_endpoint
    has_auth_ep = any(ep in content for ep in ['/auth', '/login', '/token', '/register'])
    scores['auth_endpoint'] = 9 if has_auth_ep else 4

    # example_requests — TestClient로 실제 테스트
    tthw_start = time.time()
    try:
        script = (
            f'import sys; sys.path.insert(0, r"{main_py.parent}"); '
            f'from main import app; from fastapi.testclient import TestClient; '
            f'c = TestClient(app); '
            f'r = c.get("/health"); '
            f'print("HEALTH:", r.status_code)'
        )
        result = subprocess.run(
            [sys.executable, '-c', script],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=15
        )
        tthw_seconds = round(time.time() - tthw_start, 2)
        health_ok = 'HEALTH: 200' in result.stdout
        scores['example_requests'] = 9 if health_ok else 3
        scores['tthw_actual'] = 10 if tthw_seconds < 5 else (7 if tthw_seconds < 15 else 3)
    except Exception:
        tthw_seconds = None
        scores['example_requests'] = 0
        scores['tthw_actual'] = 0
        issues.append({'dim': 'tthw_actual', 'score': 0,
                       'fix': '서버 시작 실패 — main.py import 오류 확인'})

    # response_self_doc
    has_schema = 'BaseModel' in content or 'response_model' in content
    scores['response_self_doc'] = 8 if has_schema else 3

    # friction_points — 마찰 포인트 수 (낮을수록 좋음)
    friction_count = len(issues)
    scores['friction_points'] = max(0, 10 - friction_count * 2)

    # boomerang_check — plan vs live 비교
    plan_report = _load(feature_dir / 'dev.devex-review.json')
    if plan_report.get('mode') == 'plan':
        plan_avg = plan_report.get('dx_score', 0)
        scores['boomerang_check'] = 8 if plan_avg > 0 else 5
    else:
        scores['boomerang_check'] = 5

    scores['dx_score_vs_plan'] = 7  # 기본값

    return {'scores': scores, 'issues': issues, 'mode': 'live', 'tthw_seconds': tthw_seconds}


def run(feature_dir: Path, mode: str = 'auto') -> dict:
    """Run DX review. mode: 'plan' | 'live' | 'auto' (auto-detects)."""
    # auto: 코드가 있으면 live, 없으면 plan
    if mode == 'auto':
        has_code = (feature_dir / 'code' / 'backend' / 'main.py').exists()
        mode = 'live' if has_code else 'plan'

    domain = _detect_domain(feature_dir)
    bench = _COMPETITOR_TTHW.get(domain, _COMPETITOR_TTHW['general'])

    if mode == 'plan':
        review = _plan_mode_review(feature_dir)
    else:
        review = _live_mode_review(feature_dir)

    scores = review['scores']
    issues = review['issues']

    # 전체 DX 점수 계산 (가중 평균)
    total_weight = sum(_DX_DIMENSIONS[d]['weight'] for d in scores)
    weighted_sum = sum(scores[d] * _DX_DIMENSIONS[d]['weight']
                       for d in scores if d in _DX_DIMENSIONS)
    dx_score = round(weighted_sum / max(total_weight, 1), 1)

    # TTHW 판정
    tthw_seconds = review.get('tthw_seconds')
    tthw_verdict = 'NOT_MEASURED'
    if tthw_seconds is not None:
        target = bench.get('target', 120)
        if tthw_seconds <= target:
            tthw_verdict = f'PASS ({tthw_seconds}s <= {target}s target)'
        else:
            tthw_verdict = f'SLOW ({tthw_seconds}s > {target}s target)'

    # 마찰 점수 (낮을수록 좋음)
    friction_score = len([i for i in issues if i.get('score', 10) < 5])
    gate_pass = dx_score >= 60 and friction_score <= 3

    # 개선 우선순위 (점수 낮은 순)
    priority_fixes = sorted(issues, key=lambda x: x.get('score', 10))[:5]

    report = {
        'gate_pass':       gate_pass,
        'dx_score':        dx_score,
        'mode':            mode,
        'domain':          domain,
        'tthw_seconds':    tthw_seconds,
        'tthw_verdict':    tthw_verdict,
        'tthw_target':     bench.get('target', 120),
        'competitor_bench': bench,
        'friction_score':  friction_score,
        'scores':          scores,
        'issues':          issues,
        'priority_fixes':  priority_fixes,
        'timestamp':       datetime.now().isoformat(),
    }

    # 리포트 저장
    (feature_dir / 'dev.devex-review.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8'
    )

    # devex-report.md 생성
    md = f'# DX Review Report\n\n'
    md += f'**Mode:** {mode} | **Score:** {dx_score}/10 | **Domain:** {domain}\n\n'
    md += f'**TTHW:** {tthw_verdict}\n\n'
    md += f'## Priority Fixes\n\n'
    for fix in priority_fixes:
        md += f'- [{fix["dim"]}] Score {fix["score"]}/10: {fix["fix"]}\n'
    md += f'\n## Dimension Scores\n\n'
    for dim, score in sorted(scores.items(), key=lambda x: x[1]):
        bar = '#' * score + '.' * (10 - score)
        md += f'- {dim:<30} [{bar}] {score}/10\n'
    (feature_dir / 'devex-report.md').write_text(md, encoding='utf-8')

    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    mode = sys.argv[2] if len(sys.argv) > 2 else 'auto'
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir

    report = run(feature_dir, mode)

    gate = '[PASS]' if report['gate_pass'] else '[FAIL]'
    print(f'DX Review: {gate} | Score: {report["dx_score"]}/10 | Mode: {report["mode"]}')
    print(f'  TTHW: {report["tthw_verdict"]}')
    print(f'  Friction points: {report["friction_score"]}')
    print(f'\n  Priority fixes:')
    for fix in report['priority_fixes'][:3]:
        print(f'  [{fix["score"]}/10] {fix["dim"]}: {fix["fix"][:70]}')
    sys.exit(0 if report['gate_pass'] else 1)


if __name__ == '__main__':
    main()
