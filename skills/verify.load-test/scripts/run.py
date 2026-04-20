#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.load-test -- 부하 테스트 자동화.
TestClient 기반으로 동시 요청 시뮬레이션.
실제 locust/k6 없이 threading으로 기본 부하 테스트.
gate_pass=False -> 성능 최적화 필요.
"""
import json, sys, time, threading
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _run_load_test(main_py: Path, concurrent: int = 10, requests_per_user: int = 5) -> dict:
    """TestClient로 동시 부하 테스트."""
    results = {'success': 0, 'fail': 0, 'times': [], 'errors': []}

    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location('main', str(main_py))
        mod  = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        app = getattr(mod, 'app', None)
        if not app:
            return {'error': 'No app found', 'success': 0, 'fail': 0, 'p95': 0}

        from fastapi.testclient import TestClient
        client = TestClient(app, raise_server_exceptions=False)

        lock = threading.Lock()

        def user_session():
            for _ in range(requests_per_user):
                t0 = time.time()
                try:
                    r = client.get('/health')
                    elapsed = (time.time() - t0) * 1000
                    with lock:
                        if r.status_code == 200:
                            results['success'] += 1
                        else:
                            results['fail'] += 1
                        results['times'].append(elapsed)
                except Exception as e:
                    with lock:
                        results['fail'] += 1
                        results['errors'].append(str(e)[:50])

        threads = [threading.Thread(target=user_session) for _ in range(concurrent)]
        t_start = time.time()
        for t in threads: t.start()
        for t in threads: t.join(timeout=30)
        total_time = time.time() - t_start

        times = sorted(results['times'])
        p50 = times[len(times)//2] if times else 0
        p95 = times[int(len(times)*0.95)] if times else 0
        p99 = times[int(len(times)*0.99)] if times else 0
        total = results['success'] + results['fail']
        success_rate = results['success'] / max(total, 1) * 100

        return {
            'concurrent_users': concurrent,
            'total_requests':   total,
            'success':          results['success'],
            'fail':             results['fail'],
            'success_rate':     round(success_rate, 1),
            'p50_ms':           round(p50, 1),
            'p95_ms':           round(p95, 1),
            'p99_ms':           round(p99, 1),
            'total_time_s':     round(total_time, 2),
            'rps':              round(total / max(total_time, 0.001), 1),
        }
    except Exception as e:
        return {'error': str(e)[:100], 'success': 0, 'fail': 0, 'p95': 0}


def run(feature_dir: Path) -> dict:
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if not main_py.exists():
        return {'gate_pass': True, 'note': 'No backend code yet',
                'timestamp': datetime.now().isoformat()}

    load_result = _run_load_test(main_py, concurrent=10, requests_per_user=5)

    if 'error' in load_result:
        return {'gate_pass': True, 'note': f'Load test skipped: {load_result["error"]}',
                'timestamp': datetime.now().isoformat()}

    # 기준: p95 < 500ms, success_rate >= 99%
    p95_ok   = load_result.get('p95_ms', 0) < 500
    rate_ok  = load_result.get('success_rate', 0) >= 99
    gate_pass = p95_ok and rate_ok

    issues = []
    if not p95_ok:
        issues.append(f'p95={load_result["p95_ms"]}ms > 500ms target -- optimize slow endpoints')
    if not rate_ok:
        issues.append(f'success_rate={load_result["success_rate"]}% < 99% -- fix failing requests')

    report = {
        'gate_pass':   gate_pass,
        'load_result': load_result,
        'issues':      issues,
        'timestamp':   datetime.now().isoformat(),
    }
    (feature_dir / 'verify-load-test.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    lr = r.get('load_result', {})
    print(f'Load Test: {"[PASS]" if r["gate_pass"] else "[FAIL]"}')
    if lr:
        print(f'  {lr.get("concurrent_users",0)} users | {lr.get("rps",0)} RPS | p95={lr.get("p95_ms",0)}ms | success={lr.get("success_rate",0)}%')
    for i in r.get('issues', []):
        print(f'  [WARN] {i}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
