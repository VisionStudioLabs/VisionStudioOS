#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
refactor.duplication -- 코드 중복 감지 + DRY 원칙 적용 제안.
동일하거나 유사한 코드 블록을 찾아 추출 제안.
"""
import json, re, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(p: Path) -> str:
    return p.read_text(encoding='utf-8', errors='replace') if p.exists() else ''


def _find_duplicates(code: str) -> list:
    issues = []
    lines = code.splitlines()

    # 1. 동일한 코드 블록 감지 (5줄 이상)
    block_size = 5
    blocks = {}
    for i in range(len(lines) - block_size):
        block = '\n'.join(l.strip() for l in lines[i:i+block_size] if l.strip())
        if len(block) > 50:  # 의미있는 블록만
            if block in blocks:
                issues.append({
                    'type': 'DUPLICATE_BLOCK',
                    'severity': 'HIGH',
                    'line1': blocks[block] + 1,
                    'line2': i + 1,
                    'fix': f'Extract duplicate block (L{blocks[block]+1} and L{i+1}) into a shared function',
                })
            else:
                blocks[block] = i

    # 2. 유사한 함수 패턴 감지
    func_bodies = {}
    for m in re.finditer(r'def\s+(\w+)\s*\([^)]*\):(.*?)(?=def\s+|\Z)', code, re.DOTALL):
        name = m.group(1)
        body = re.sub(r'\s+', ' ', m.group(2).strip())[:100]
        if len(body) > 20:
            if body in func_bodies:
                issues.append({
                    'type': 'SIMILAR_FUNCTION',
                    'severity': 'MEDIUM',
                    'func1': func_bodies[body],
                    'func2': name,
                    'fix': f'Merge similar functions {func_bodies[body]}() and {name}() with parameters',
                })
            else:
                func_bodies[body] = name

    # 3. 반복되는 import 패턴
    imports = re.findall(r'^(?:import|from)\s+\S+', code, re.MULTILINE)
    seen_imports = set()
    for imp in imports:
        if imp in seen_imports:
            issues.append({
                'type': 'DUPLICATE_IMPORT',
                'severity': 'LOW',
                'import': imp,
                'fix': f'Remove duplicate: {imp}',
            })
        seen_imports.add(imp)

    # 4. 매직 넘버 중복
    numbers = re.findall(r'\b(\d{3,})\b', code)
    num_counts = {}
    for n in numbers:
        num_counts[n] = num_counts.get(n, 0) + 1
    for n, count in num_counts.items():
        if count >= 3 and n not in ('200', '404', '422', '500', '100'):
            issues.append({
                'type': 'MAGIC_NUMBER',
                'severity': 'LOW',
                'value': n,
                'count': count,
                'fix': f'Extract magic number {n} (used {count}x) into a named constant',
            })

    return issues[:15]


def run(feature_dir: Path) -> dict:
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if not main_py.exists():
        return {'gate_pass': True, 'issues': [], 'dry_score': 100,
                'note': 'No code yet', 'timestamp': datetime.now().isoformat()}

    code = _load(main_py)
    issues = _find_duplicates(code)
    high = sum(1 for i in issues if i['severity'] == 'HIGH')
    score = max(0, 100 - high * 15 - len(issues) * 3)

    report = {
        'gate_pass':  True,  # 고도화 제안, 차단 안 함
        'issues':     issues,
        'issue_count': len(issues),
        'dry_score':  score,
        'timestamp':  datetime.now().isoformat(),
    }
    (feature_dir / 'refactor-duplication.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Duplication: [PASS] | DRY Score: {r["dry_score"]}/100 | Issues: {r["issue_count"]}')
    for i in r['issues'][:5]: print(f'  [{i["severity"]}] {i["type"]}: {i["fix"][:70]}')
    sys.exit(0)

if __name__ == '__main__': main()
