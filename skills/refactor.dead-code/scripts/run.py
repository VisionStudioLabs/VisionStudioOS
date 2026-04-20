#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
refactor.dead-code -- 사용되지 않는 코드 자동 감지 + 제거 제안.
고도화 루프: 코드 품질을 지속적으로 향상.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _find_dead_code(code: str) -> list:
    issues = []
    lines = code.splitlines()

    # 정의된 함수 목록
    defined = set(re.findall(r'^def\s+(\w+)\s*\(', code, re.MULTILINE))
    # 호출된 함수 목록 (정의 제외)
    called = set(re.findall(r'(?<!def\s)(\w+)\s*\(', code))
    # 미사용 함수 (private 제외)
    unused_funcs = [f for f in defined if f not in called and not f.startswith('_')
                    and f not in ('main', 'app', 'router')]
    for f in unused_funcs[:5]:
        issues.append({'type': 'UNUSED_FUNCTION', 'severity': 'LOW',
                       'name': f, 'fix': f'Remove or use function: {f}'})

    # 주석 처리된 코드 블록
    commented_code = 0
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('#') and any(kw in stripped for kw in
                                             ['def ', 'class ', 'import ', 'return ', 'if ', 'for ']):
            commented_code += 1
    if commented_code > 3:
        issues.append({'type': 'COMMENTED_CODE', 'severity': 'LOW',
                       'name': f'{commented_code} lines',
                       'fix': 'Remove commented-out code blocks'})

    # TODO/FIXME 마커
    todos = [(i+1, l.strip()) for i, l in enumerate(lines)
             if re.search(r'#\s*(TODO|FIXME|HACK|XXX)', l, re.IGNORECASE)]
    for lineno, todo in todos[:3]:
        issues.append({'type': 'TODO_MARKER', 'severity': 'LOW',
                       'name': f'L{lineno}: {todo[:60]}',
                       'fix': 'Resolve TODO/FIXME before shipping'})

    # 중복 import
    imports = re.findall(r'^import\s+(\w+)|^from\s+(\w+)', code, re.MULTILINE)
    seen = set()
    for imp in imports:
        name = imp[0] or imp[1]
        if name in seen:
            issues.append({'type': 'DUPLICATE_IMPORT', 'severity': 'LOW',
                           'name': name, 'fix': f'Remove duplicate import: {name}'})
        seen.add(name)

    return issues


def run(feature_dir: Path) -> dict:
    main_py = _load(feature_dir / 'code' / 'backend' / 'main.py')
    if not main_py:
        return {'gate_pass': True, 'issues': [], 'note': 'No code yet',
                'timestamp': datetime.now().isoformat()}

    issues = _find_dead_code(main_py)
    score = max(0, 100 - len(issues) * 5)

    report = {
        'gate_pass':    True,  # 고도화 제안, 차단 안 함
        'issues':       issues,
        'issue_count':  len(issues),
        'quality_score': score,
        'timestamp':    datetime.now().isoformat(),
    }
    (feature_dir / 'refactor-dead-code.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Dead Code: [PASS] | Score: {r["quality_score"]}/100 | Issues: {r["issue_count"]}')
    for i in r['issues'][:5]: print(f'  [{i["severity"]}] {i["type"]}: {i["fix"][:70]}')
    sys.exit(0)

if __name__ == '__main__': main()
