#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
docs.api-changelog -- API 변경사항 자동 changelog 생성.
이전 openapi.json vs 현재 openapi.json 비교로 변경사항 추적.
하위 호환성 파괴 변경 감지.
"""
import json, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent
KNOWLEDGE_FILE = ROOT / '.vision' / 'learn' / 'knowledge.json'


def _load(p: Path):
    if not p.exists(): return {}
    try: return json.loads(p.read_text(encoding='utf-8', errors='replace'))
    except Exception: return {}


def _compare_specs(prev: dict, curr: dict) -> dict:
    """두 OpenAPI spec 비교."""
    changes = {'added': [], 'removed': [], 'modified': [], 'breaking': []}

    prev_paths = prev.get('paths', {})
    curr_paths = curr.get('paths', {})

    # 추가된 엔드포인트
    for path in curr_paths:
        if path not in prev_paths:
            for method in curr_paths[path]:
                changes['added'].append(f'{method.upper()} {path}')

    # 제거된 엔드포인트 (BREAKING)
    for path in prev_paths:
        if path not in curr_paths:
            for method in prev_paths[path]:
                changes['removed'].append(f'{method.upper()} {path}')
                changes['breaking'].append(f'REMOVED: {method.upper()} {path}')

    # 수정된 엔드포인트
    for path in curr_paths:
        if path in prev_paths:
            curr_methods = set(curr_paths[path].keys())
            prev_methods = set(prev_paths[path].keys())
            for method in curr_methods - prev_methods:
                changes['added'].append(f'{method.upper()} {path} (new method)')
            for method in prev_methods - curr_methods:
                changes['removed'].append(f'{method.upper()} {path} (method removed)')
                changes['breaking'].append(f'METHOD_REMOVED: {method.upper()} {path}')

    return changes


def _generate_changelog_entry(changes: dict, version: str) -> str:
    """changelog 항목 생성."""
    now = datetime.now().strftime('%Y-%m-%d')
    entry = f'\n## [{version}] - {now}\n\n'

    if changes['breaking']:
        entry += '### ⚠️ Breaking Changes\n'
        for c in changes['breaking']:
            entry += f'- {c}\n'
        entry += '\n'

    if changes['added']:
        entry += '### Added\n'
        for c in changes['added']:
            entry += f'- {c}\n'
        entry += '\n'

    if changes['removed']:
        entry += '### Removed\n'
        for c in changes['removed']:
            entry += f'- {c}\n'
        entry += '\n'

    if not any([changes['added'], changes['removed'], changes['modified']]):
        entry += '### No API changes\n\n'

    return entry


def run(feature_dir: Path) -> dict:
    curr_spec = _load(feature_dir / 'openapi.json')
    if not curr_spec:
        return {'gate_pass': True, 'changes': {}, 'breaking_count': 0,
                'note': 'No openapi.json yet', 'timestamp': datetime.now().isoformat()}

    # 이전 spec 로드 (knowledge.json에서)
    kd = _load(KNOWLEDGE_FILE)
    ctx = _load(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')
    prev_spec = kd.get('api_specs', {}).get(domain, {})

    changes = _compare_specs(prev_spec, curr_spec) if prev_spec else {'added': [], 'removed': [], 'modified': [], 'breaking': []}

    # 현재 spec 저장
    kd.setdefault('api_specs', {})[domain] = curr_spec
    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')

    # CHANGELOG.md 업데이트
    changelog_path = feature_dir / 'CHANGELOG.md'
    existing = changelog_path.read_text(encoding='utf-8', errors='replace') if changelog_path.exists() else '# API Changelog\n'

    # 버전 추정
    pipe_report = _load(feature_dir / 'pipeline-report.json')
    version = f'1.{len(kd.get("executions", []))}.0'

    entry = _generate_changelog_entry(changes, version)
    if '# API Changelog' in existing:
        new_content = existing.replace('# API Changelog\n', f'# API Changelog\n{entry}')
    else:
        new_content = f'# API Changelog\n{entry}{existing}'

    changelog_path.write_text(new_content, encoding='utf-8')

    breaking_count = len(changes.get('breaking', []))
    report = {
        'gate_pass':     breaking_count == 0,  # breaking change는 경고
        'changes':       changes,
        'breaking_count': breaking_count,
        'added_count':   len(changes.get('added', [])),
        'removed_count': len(changes.get('removed', [])),
        'timestamp':     datetime.now().isoformat(),
    }
    (feature_dir / 'docs-api-changelog.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    gate = '[PASS]' if r['gate_pass'] else '[WARN]'
    print(f'API Changelog: {gate} | Added: {r["added_count"]} | Removed: {r["removed_count"]} | Breaking: {r["breaking_count"]}')
    for b in r.get('changes', {}).get('breaking', [])[:3]:
        print(f'  [BREAKING] {b}')
    sys.exit(0)

if __name__ == '__main__': main()
