#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.business-logic -- PRD 비즈니스 규칙 -> 코드 구현 검증.
Layer 2: PRD의 Success Criteria가 코드에 구현됐는지 검증.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _extract_success_criteria(prd: str) -> list:
    """PRD에서 Success Criteria 추출."""
    criteria = []
    in_success = False
    for line in prd.splitlines():
        if re.search(r'success criteria|success_criteria|성공 기준', line, re.IGNORECASE):
            in_success = True
            continue
        if in_success and line.startswith('#'):
            break
        if in_success and line.strip().startswith('-'):
            c = line.strip()[1:].strip()
            if c:
                criteria.append(c[:100])
    return criteria[:10]


def _verify_criteria_in_code(criteria: list, code: str) -> list:
    """Success Criteria가 코드에 반영됐는지 검증."""
    gaps = []
    code_lower = code.lower()

    for criterion in criteria:
        c_lower = criterion.lower()
        # 측정 가능한 기준 추출
        has_number = bool(re.search(r'\d+', criterion))
        has_percent = '%' in criterion
        has_ms = 'ms' in c_lower

        # 성능 기준
        if has_ms and 'response' in c_lower:
            if 'timeout' not in code_lower and 'response_time' not in code_lower:
                gaps.append({
                    'type': 'PERF_CRITERION_NOT_ENFORCED',
                    'severity': 'MEDIUM',
                    'criterion': criterion[:60],
                    'fix': 'Add response time monitoring/assertion in code',
                })

        # 커버리지 기준
        if has_percent and 'coverage' in c_lower:
            pass  # 이미 verify.coverage-drill에서 처리

        # 인증 기준
        if any(kw in c_lower for kw in ['auth', 'login', 'jwt', '인증']):
            if 'jwt' not in code_lower and 'bearer' not in code_lower:
                gaps.append({
                    'type': 'AUTH_CRITERION_NOT_IMPLEMENTED',
                    'severity': 'HIGH',
                    'criterion': criterion[:60],
                    'fix': 'Implement authentication as specified in Success Criteria',
                })

    return gaps


def run(feature_dir: Path) -> dict:
    prd = _load(feature_dir / 'feature.spec.md')
    code = _load(feature_dir / 'code' / 'backend' / 'main.py')

    if not prd:
        return {'gate_pass': True, 'gaps': [], 'logic_score': 100,
                'note': 'No PRD', 'timestamp': datetime.now().isoformat()}

    criteria = _extract_success_criteria(prd)
    gaps = _verify_criteria_in_code(criteria, code) if code else []

    high = sum(1 for g in gaps if g['severity'] == 'HIGH')
    score = max(0, 100 - high * 15 - len(gaps) * 5)

    report = {
        'gate_pass':    high == 0,
        'gaps':         gaps,
        'criteria_found': len(criteria),
        'logic_score':  score,
        'timestamp':    datetime.now().isoformat(),
    }
    (feature_dir / 'verify-business-logic.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Business Logic: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Score: {r["logic_score"]}/100 | Criteria: {r["criteria_found"]}')
    for g in r['gaps'][:5]: print(f'  [{g["severity"]}] {g["type"]}: {g["fix"][:70]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
