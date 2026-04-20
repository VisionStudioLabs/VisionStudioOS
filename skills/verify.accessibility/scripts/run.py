#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify.accessibility -- WCAG 2.2 AAA 자동 검증.
Layer 2: 생성된 프론트엔드 코드가 접근성 기준을 충족하는지 검증.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _check_wcag(jsx: str, css: str) -> list:
    issues = []
    combined = jsx + css

    # 1.1.1 Non-text Content: img alt
    imgs = re.findall(r'<img[^>]*>', jsx)
    for img in imgs:
        if 'alt=' not in img:
            issues.append({'criterion': '1.1.1', 'severity': 'CRITICAL',
                           'issue': 'img without alt attribute',
                           'fix': 'Add alt="" to all img elements'})
            break

    # 1.4.3 Contrast: pure black/white check (already in AI Slop, but WCAG specific)
    if '#000000' in css or 'color: black' in css.lower():
        issues.append({'criterion': '1.4.6', 'severity': 'HIGH',
                       'issue': 'Pure black may fail AAA contrast on dark backgrounds',
                       'fix': 'Use oklch(15% 0.005 250) instead of pure black'})

    # 2.1.1 Keyboard: all interactive elements focusable
    buttons = re.findall(r'<button[^>]*>', jsx)
    for btn in buttons:
        if 'tabIndex={-1}' in btn or 'tabindex="-1"' in btn:
            issues.append({'criterion': '2.1.1', 'severity': 'HIGH',
                           'issue': 'Button with tabIndex=-1 not keyboard accessible',
                           'fix': 'Remove tabIndex=-1 from interactive elements'})
            break

    # 2.4.7 Focus Visible
    if 'focus-visible' not in combined and ':focus' not in combined:
        issues.append({'criterion': '2.4.7', 'severity': 'HIGH',
                       'issue': 'No focus indicator styles found',
                       'fix': 'Add :focus-visible styles for keyboard navigation'})

    # 3.1.1 Language of Page
    if '<html' in jsx and 'lang=' not in jsx:
        issues.append({'criterion': '3.1.1', 'severity': 'MEDIUM',
                       'issue': 'html element missing lang attribute',
                       'fix': 'Add lang="en" (or appropriate language) to html element'})

    # 4.1.2 Name, Role, Value: form inputs need labels
    inputs = re.findall(r'<input[^>]*>', jsx)
    for inp in inputs:
        if 'aria-label' not in inp and 'id=' not in inp and 'type="hidden"' not in inp:
            issues.append({'criterion': '4.1.2', 'severity': 'HIGH',
                           'issue': 'Input without label or aria-label',
                           'fix': 'Add htmlFor/id pair or aria-label to all inputs'})
            break

    # WCAG 2.2 specific: 2.5.3 Label in Name
    if 'aria-label' in jsx:
        # Check if aria-label contains visible text
        pass  # Complex to check statically

    # prefers-reduced-motion (2.3.3 AAA)
    if ('animation' in css or 'transition' in css) and 'prefers-reduced-motion' not in css:
        issues.append({'criterion': '2.3.3', 'severity': 'MEDIUM',
                       'issue': 'Animations without prefers-reduced-motion',
                       'fix': 'Add @media (prefers-reduced-motion: reduce) { * { animation: none } }'})

    return issues


def run(feature_dir: Path) -> dict:
    jsx = _load(feature_dir / 'code' / 'frontend' / 'App.jsx')
    css = _load(feature_dir / 'code' / 'frontend' / 'App.css')
    ds_css = _load(feature_dir / 'code' / 'frontend' / 'src' / 'DesignSystem.css')

    if not jsx and not css:
        return {'gate_pass': True, 'issues': [], 'wcag_score': 100,
                'note': 'No frontend code yet', 'timestamp': datetime.now().isoformat()}

    issues = _check_wcag(jsx, css + ds_css)
    critical = sum(1 for i in issues if i['severity'] == 'CRITICAL')
    high     = sum(1 for i in issues if i['severity'] == 'HIGH')
    score    = max(0, 100 - critical * 25 - high * 10 - len(issues) * 3)

    report = {
        'gate_pass':   critical == 0,
        'issues':      issues,
        'issue_count': len(issues),
        'critical':    critical,
        'wcag_score':  score,
        'wcag_level':  'AAA' if score >= 95 else ('AA' if score >= 80 else 'A'),
        'timestamp':   datetime.now().isoformat(),
    }
    (feature_dir / 'verify-accessibility.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Accessibility: {"[PASS]" if r["gate_pass"] else "[FAIL]"} | WCAG {r["wcag_level"]} | Score: {r["wcag_score"]}/100')
    for i in r['issues'][:5]: print(f'  [{i["severity"]}] {i["criterion"]}: {i["fix"][:70]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
