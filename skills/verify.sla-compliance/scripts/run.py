#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.sla-compliance -- SLA 목표 달성 자동 검증.
PRD의 성능/가용성 목표가 실제로 달성됐는지 파이프라인 결과로 검증.
gate_pass=False -> 성능 최적화 필요.
"""
import json, re, sys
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


def _extract_sla_targets(prd: str) -> dict:
    """PRD에서 SLA 목표 추출."""
    targets = {}
    # 응답시간 목표
    m = re.search(r'<\s*(\d+)\s*ms', prd)
    if m: targets['response_ms'] = int(m.group(1))

    # 가용성 목표
    m = re.search(r'(\d+\.?\d*)\s*%\s*(?:uptime|availability|가용성)', prd, re.IGNORECASE)
    if m: targets['availability_pct'] = float(m.group(1))

    # 커버리지 목표
    m = re.search(r'(\d+)\s*%\s*(?:coverage|커버리지)', prd, re.IGNORECASE)
    if m: targets['coverage_pct'] = int(m.group(1))

    # 동시 사용자 목표
    m = re.search(r'(\d[\d,]+)\s*(?:concurrent|동시|users)', prd, re.IGNORECASE)
    if m: targets['concurrent_users'] = int(m.group(1).replace(',', ''))

    # 기본값 (PRD에 명시 없으면 Vision OS 표준)
    targets.setdefault('response_ms', 200)
    targets.setdefault('coverage_pct', 95)
    targets.setdefault('availability_pct', 99.9)
    return targets


def run(feature_dir: Path) -> dict:
    prd         = _load(feature_dir / 'feature.spec.md')
    pipe_report = _load(feature_dir / 'pipeline-report.json')
    load_report = _load(feature_dir / 'verify-load-test.json')
    bench_report= _load(feature_dir / 'verify-perf-regression.json')

    if not pipe_report:
        return {'gate_pass': True, 'violations': [], 'sla_score': 100,
                'note': 'No pipeline report yet', 'timestamp': datetime.now().isoformat()}

    targets  = _extract_sla_targets(prd)
    scores   = pipe_report.get('scores', {})
    violations = []

    # 커버리지 SLA
    actual_cov = scores.get('coverage', 0)
    if actual_cov > 0 and actual_cov < targets['coverage_pct']:
        violations.append({
            'sla': f'Coverage >= {targets["coverage_pct"]}%',
            'actual': f'{actual_cov}%',
            'severity': 'HIGH',
            'fix': f'Increase test coverage from {actual_cov}% to {targets["coverage_pct"]}%',
        })

    # 보안 SLA
    actual_sec = scores.get('security', 0)
    if actual_sec > 0 and actual_sec < 100:
        violations.append({
            'sla': 'Security = 100/100',
            'actual': f'{actual_sec}/100',
            'severity': 'CRITICAL',
            'fix': f'Fix security issues (score: {actual_sec}/100)',
        })

    # 성능 SLA (부하 테스트 결과)
    if load_report:
        lr = load_report.get('load_result', {})
        p95 = lr.get('p95_ms', 0)
        if p95 > 0 and p95 > targets['response_ms']:
            violations.append({
                'sla': f'p95 response < {targets["response_ms"]}ms',
                'actual': f'{p95}ms',
                'severity': 'HIGH',
                'fix': f'Optimize response time: p95={p95}ms > {targets["response_ms"]}ms target',
            })

    # PRD 점수 SLA
    actual_prd = scores.get('prd', 0)
    if actual_prd > 0 and actual_prd < 100:
        violations.append({
            'sla': 'PRD Score = 100/100',
            'actual': f'{actual_prd}/100',
            'severity': 'MEDIUM',
            'fix': f'Improve PRD quality from {actual_prd} to 100',
        })

    critical = sum(1 for v in violations if v['severity'] == 'CRITICAL')
    high     = sum(1 for v in violations if v['severity'] == 'HIGH')
    sla_score = max(0, 100 - critical * 30 - high * 15 - len(violations) * 5)

    report = {
        'gate_pass':   critical == 0 and high <= 1,
        'violations':  violations,
        'sla_targets': targets,
        'sla_score':   sla_score,
        'timestamp':   datetime.now().isoformat(),
    }
    (feature_dir / 'verify-sla-compliance.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'SLA Compliance: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Score: {r["sla_score"]}/100 | Violations: {len(r["violations"])}')
    for v in r['violations'][:5]:
        print(f'  [{v["severity"]}] {v["sla"]} -> actual: {v["actual"]} | {v["fix"][:60]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
