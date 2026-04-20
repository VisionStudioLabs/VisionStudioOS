#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.perf-regression -- 성능 회귀 감지.
Layer 2: 이전 실행 대비 성능 저하 시 알림 + 자동 최적화 제안.
"""
import json, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
KNOWLEDGE_FILE = ROOT / '.vision' / 'learn' / 'knowledge.json'


def _load(p: Path) -> dict:
    if not p.exists(): return {}
    try: return json.loads(p.read_text(encoding='utf-8', errors='replace'))
    except Exception: return {}


def run(feature_dir: Path) -> dict:
    pipe_report = _load(feature_dir / 'pipeline-report.json')
    bench_report = _load(feature_dir / 'benchmark-report.json')
    kd = _load(KNOWLEDGE_FILE)

    scores = pipe_report.get('scores', {})
    current_perf = scores.get('performance', scores.get('response_ms', 0))
    current_cov  = scores.get('coverage', 0)

    # 이전 실행 기준값 로드
    ctx = _load(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')
    history = kd.get('executions', [])
    domain_history = [e for e in history if e.get('feature_type') == domain]

    regressions = []
    if domain_history:
        prev = domain_history[-1].get('scores', {})
        prev_perf = prev.get('performance', 0)
        prev_cov  = prev.get('coverage', 0)

        # 성능 회귀 감지 (10% 이상 저하)
        if prev_perf > 0 and current_perf > 0:
            delta = current_perf - prev_perf
            if delta < -10:
                regressions.append({
                    'type': 'PERFORMANCE_REGRESSION',
                    'severity': 'HIGH',
                    'prev': prev_perf,
                    'current': current_perf,
                    'delta': delta,
                    'fix': f'Performance dropped {abs(delta):.0f}pts -- check N+1 queries, add caching',
                })

        # 커버리지 회귀 감지
        if prev_cov > 0 and current_cov > 0:
            delta_cov = current_cov - prev_cov
            if delta_cov < -5:
                regressions.append({
                    'type': 'COVERAGE_REGRESSION',
                    'severity': 'MEDIUM',
                    'prev': prev_cov,
                    'current': current_cov,
                    'delta': delta_cov,
                    'fix': f'Coverage dropped {abs(delta_cov):.0f}pp -- add tests for new code',
                })

    # 현재 성능 기준값 저장
    perf_baseline = kd.setdefault('perf_baselines', {})
    perf_baseline[domain] = {
        'performance': current_perf,
        'coverage': current_cov,
        'timestamp': datetime.now().isoformat(),
    }
    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')

    high = sum(1 for r in regressions if r['severity'] == 'HIGH')
    report = {
        'gate_pass':    high == 0,
        'regressions':  regressions,
        'current_perf': current_perf,
        'current_cov':  current_cov,
        'domain':       domain,
        'timestamp':    datetime.now().isoformat(),
    }
    (feature_dir / 'verify-perf-regression.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Perf Regression: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Regressions: {len(r["regressions"])}')
    for reg in r['regressions']:
        print(f'  [{reg["severity"]}] {reg["type"]}: {reg["fix"][:70]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
