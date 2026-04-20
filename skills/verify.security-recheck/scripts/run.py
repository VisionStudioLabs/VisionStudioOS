#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.security-recheck -- 보안 수정 후 재스캔 루프.
Layer 2: stage8 보안 수정 후 CRITICAL이 실제로 해결됐는지 재검증.
gate_pass=False -> stage8 재실행 트리거.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _check_critical_patterns(code: str) -> list:
    """CRITICAL 보안 패턴 재검사."""
    issues = []
    patterns = [
        (r'(?i)(password|secret|api_key)\s*=\s*["\'][^"\']{6,}["\']', 'HARDCODED_SECRET', 'CRITICAL'),
        (r'eval\s*\(', 'EVAL_INJECTION', 'CRITICAL'),
        (r'execute\s*\(\s*f["\']', 'SQL_INJECTION', 'CRITICAL'),
        (r'shell\s*=\s*True', 'SHELL_INJECTION', 'HIGH'),
        (r'(?i)md5\s*\(|sha1\s*\(', 'WEAK_CRYPTO', 'HIGH'),
        (r'DEBUG\s*=\s*True', 'DEBUG_ENABLED', 'HIGH'),
    ]
    for pat, label, sev in patterns:
        if re.search(pat, code):
            issues.append({'type': label, 'severity': sev,
                           'fix': f'Remove/fix {label} pattern'})
    return issues


def run(feature_dir: Path) -> dict:
    main_py = _load(feature_dir / 'code' / 'backend' / 'main.py')
    auth_py = _load(feature_dir / 'code' / 'backend' / 'auth.py')
    code = main_py + auth_py

    # 이전 보안 리포트 확인
    prev_report = {}
    sr = feature_dir / 'security-report.json'
    if sr.exists():
        try: prev_report = json.loads(sr.read_text(encoding='utf-8', errors='replace'))
        except Exception: pass

    prev_critical = prev_report.get('critical_count', 0)
    issues = _check_critical_patterns(code)
    critical = sum(1 for i in issues if i['severity'] == 'CRITICAL')
    high     = sum(1 for i in issues if i['severity'] == 'HIGH')

    # 개선 여부 판단
    improved = critical < prev_critical if prev_critical > 0 else True
    gate_pass = critical == 0

    report = {
        'gate_pass':     gate_pass,
        'critical':      critical,
        'high':          high,
        'issues':        issues,
        'prev_critical': prev_critical,
        'improved':      improved,
        'recheck_score': max(0, 100 - critical * 30 - high * 10),
        'timestamp':     datetime.now().isoformat(),
    }
    (feature_dir / 'verify-security-recheck.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Security Recheck: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Critical: {r["critical"]} | Score: {r["recheck_score"]}/100')
    for i in r['issues'][:3]: print(f'  [{i["severity"]}] {i["type"]}: {i["fix"]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
