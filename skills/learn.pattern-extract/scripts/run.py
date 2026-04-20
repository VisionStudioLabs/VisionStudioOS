#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
learn.pattern-extract -- 성공 패턴 자동 추출 -> 다음 feature에 적용.
학습 루프: 파이프라인 성공 실행에서 패턴을 추출해 knowledge.json에 저장.
다음 feature 실행 시 자동으로 이 패턴이 주입됨.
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


def _extract_patterns(feature_dir: Path, pipe_report: dict) -> dict:
    """성공한 파이프라인에서 재사용 가능한 패턴 추출."""
    patterns = {}
    scores = pipe_report.get('scores', {})
    ctx = _load(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')

    # 코드 패턴 추출
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if main_py.exists():
        code = main_py.read_text(encoding='utf-8', errors='replace')
        # 성공적인 미들웨어 패턴
        middlewares = re.findall(r'app\.add_middleware\((\w+)', code)
        if middlewares:
            patterns['middlewares'] = middlewares

        # 성공적인 의존성 패턴
        deps = re.findall(r'Depends\((\w+)\)', code)
        if deps:
            patterns['dependencies'] = list(set(deps))[:5]

        # 성공적인 에러 처리 패턴
        if 'HTTPException' in code and 'status_code' in code:
            patterns['error_handling'] = 'HTTPException with status_code'

    # 디자인 패턴 추출
    design_report = _load(feature_dir / 'design-html-report.json')
    if design_report.get('variant_used'):
        patterns['design_variant'] = design_report['variant_used']
        patterns['design_color'] = design_report.get('color_primary', '')
        patterns['design_aesthetic'] = design_report.get('aesthetic', '')

    # 성능 패턴
    if scores.get('performance', 0) >= 90:
        patterns['performance_achieved'] = True
        patterns['performance_score'] = scores['performance']

    # 보안 패턴
    if scores.get('security', 0) >= 100:
        patterns['security_achieved'] = True

    # 테스트 패턴
    if scores.get('coverage', 0) >= 95:
        patterns['coverage_achieved'] = True
        patterns['coverage_pct'] = scores['coverage']

    return {'domain': domain, 'patterns': patterns, 'scores': scores}


def run(feature_dir: Path) -> dict:
    pipe_report = _load(feature_dir / 'pipeline-report.json')
    if not pipe_report.get('pipeline_success'):
        return {'gate_pass': True, 'extracted': 0,
                'note': 'Pipeline not successful -- no patterns to extract',
                'timestamp': datetime.now().isoformat()}

    extracted = _extract_patterns(feature_dir, pipe_report)
    domain = extracted['domain']
    patterns = extracted['patterns']

    if not patterns:
        return {'gate_pass': True, 'extracted': 0,
                'note': 'No patterns found', 'timestamp': datetime.now().isoformat()}

    # knowledge.json에 저장
    kd = _load(KNOWLEDGE_FILE)
    domain_patterns = kd.setdefault('patterns', {}).setdefault(domain, {})

    # 성공 패턴 누적 (기존 + 신규)
    success_patterns = domain_patterns.setdefault('success_patterns', [])
    success_patterns.append({
        'feature': feature_dir.name,
        'timestamp': datetime.now().isoformat(),
        'patterns': patterns,
    })
    domain_patterns['success_patterns'] = success_patterns[-10:]  # 최근 10개 유지

    # 코드 표준 업데이트
    if patterns.get('middlewares'):
        code_standards = domain_patterns.setdefault('code_standards', [])
        for mw in patterns['middlewares']:
            std = f'Use {mw} middleware'
            if std not in code_standards:
                code_standards.append(std)

    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')

    report = {
        'gate_pass':  True,
        'extracted':  len(patterns),
        'domain':     domain,
        'patterns':   patterns,
        'timestamp':  datetime.now().isoformat(),
    }
    (feature_dir / 'learn-pattern-extract.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Pattern Extract: [PASS] | Extracted: {r["extracted"]} patterns | Domain: {r.get("domain","?")}')
    for k, v in list(r.get('patterns', {}).items())[:5]:
        print(f'  [{k}]: {str(v)[:60]}')
    sys.exit(0)

if __name__ == '__main__': main()
