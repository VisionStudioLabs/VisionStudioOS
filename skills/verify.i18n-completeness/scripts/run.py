#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.i18n-completeness -- 모든 텍스트가 i18n 처리됐는지 검증.
Layer 2: 하드코딩된 텍스트 감지 -> i18n 처리 제안.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _find_hardcoded_text(jsx: str) -> list:
    issues = []
    # JSX 텍스트 노드에서 하드코딩된 문자열 찾기
    # >Some Text< 패턴
    text_nodes = re.findall(r'>([A-Z][a-zA-Z\s]{3,50})<', jsx)
    hardcoded = [t.strip() for t in text_nodes
                 if not t.strip().startswith('{') and len(t.strip()) > 3][:10]

    for text in hardcoded[:5]:
        issues.append({
            'type': 'HARDCODED_TEXT',
            'severity': 'MEDIUM',
            'text': text[:50],
            'fix': f'Replace "{text[:30]}" with t("key") or i18n token',
        })

    # 에러 메시지 하드코딩
    error_msgs = re.findall(r'["\']([A-Z][a-zA-Z\s]{5,50}(?:error|failed|invalid)[a-zA-Z\s]*)["\']',
                            jsx, re.IGNORECASE)
    for msg in error_msgs[:3]:
        issues.append({
            'type': 'HARDCODED_ERROR_MSG',
            'severity': 'LOW',
            'text': msg[:50],
            'fix': f'Move error message to i18n: "{msg[:30]}"',
        })

    return issues


def run(feature_dir: Path) -> dict:
    jsx = _load(feature_dir / 'code' / 'frontend' / 'App.jsx')
    i18n_dir = feature_dir / 'code' / 'frontend' / 'i18n'
    has_i18n = i18n_dir.exists() or 'i18n' in jsx.lower() or 'useTranslation' in jsx

    if not jsx:
        return {'gate_pass': True, 'issues': [], 'i18n_score': 100,
                'note': 'No frontend code yet', 'timestamp': datetime.now().isoformat()}

    issues = _find_hardcoded_text(jsx)
    if not has_i18n and issues:
        issues.insert(0, {
            'type': 'NO_I18N_SETUP',
            'severity': 'HIGH',
            'text': 'No i18n library detected',
            'fix': 'Add react-i18next or similar i18n library',
        })

    score = max(0, 100 - len(issues) * 8)
    report = {
        'gate_pass':   True,  # i18n은 권고, 차단 안 함
        'issues':      issues,
        'issue_count': len(issues),
        'has_i18n':    has_i18n,
        'i18n_score':  score,
        'timestamp':   datetime.now().isoformat(),
    }
    (feature_dir / 'verify-i18n-completeness.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'i18n Completeness: [PASS] | Score: {r["i18n_score"]}/100 | Issues: {r["issue_count"]}')
    for i in r['issues'][:3]: print(f'  [{i["severity"]}] {i["type"]}: {i["fix"][:70]}')
    sys.exit(0)

if __name__ == '__main__': main()
