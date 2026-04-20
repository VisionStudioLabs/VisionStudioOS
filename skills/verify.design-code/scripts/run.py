#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.design-code -- DESIGN.md 토큰 -> CSS 반영 일관성 검증.
Layer 2 루프: 디자인 시스템이 실제 코드에 정확히 반영됐는지 검증.
gate_pass=False -> 파이프라인이 stage5 재실행 트리거.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _verify(css: str, jsx: str) -> list:
    combined = css + jsx
    gaps = []
    if 'var(--' not in combined:
        gaps.append({'type': 'NO_CSS_VARS', 'severity': 'CRITICAL',
                     'fix': 'Use CSS custom properties: var(--color-primary)'})
    if 'design.tokens.css' not in combined and 'DesignSystem.css' not in combined and 'oklch' not in combined:
        gaps.append({'type': 'NO_DESIGN_SYSTEM', 'severity': 'HIGH',
                     'fix': "Import design.tokens.css: @import '../design.tokens.css'"})
    slop = [
        (r'background[^;]*gradient', 'gradient background (AI Slop)'),
        (r'backdrop-filter[^;]*blur', 'glassmorphism (AI Slop)'),
        (r'color\s*:\s*#000000', 'pure black (AI Slop)'),
        (r'background[^;]*#ffffff', 'pure white (AI Slop)'),
    ]
    for pat, label in slop:
        if re.search(pat, combined, re.IGNORECASE):
            gaps.append({'type': 'AI_SLOP', 'severity': 'HIGH', 'fix': f'Remove {label}'})
    if ('transition' in combined or 'animation' in combined) and 'prefers-reduced-motion' not in combined:
        gaps.append({'type': 'NO_REDUCED_MOTION', 'severity': 'MEDIUM',
                     'fix': 'Add @media (prefers-reduced-motion: reduce)'})
    return gaps


def run(feature_dir: Path) -> dict:
    css = (_load(feature_dir / 'design.tokens.css') +
           _load(feature_dir / 'code/frontend/App.css') +
           _load(feature_dir / 'code/frontend/src/DesignSystem.css'))
    jsx = _load(feature_dir / 'code/frontend/App.jsx')
    if not css.strip() and not jsx.strip():
        return {'gate_pass': True, 'gaps': [], 'consistency_score': 100,
                'note': 'No frontend code yet', 'timestamp': datetime.now().isoformat()}
    gaps = _verify(css, jsx)
    critical = sum(1 for g in gaps if g['severity'] == 'CRITICAL')
    high     = sum(1 for g in gaps if g['severity'] == 'HIGH')
    score    = max(0, 100 - critical * 30 - high * 15 - len(gaps) * 5)
    report   = {'gate_pass': critical == 0 and high <= 1, 'gaps': gaps,
                'gap_count': len(gaps), 'critical': critical, 'high': high,
                'consistency_score': score, 'timestamp': datetime.now().isoformat()}
    (feature_dir / 'verify-design-code.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Design->Code: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | Score: {r["consistency_score"]}/100 | Gaps: {r["gap_count"]}')
    for g in r['gaps'][:5]: print(f'  [{g["severity"]}] {g["type"]}: {g["fix"][:70]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
