#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ops.rollback-plan -- 자동 롤백 계획 생성 + 검증.
배포 실패 시 즉시 롤백할 수 있는 계획을 자동으로 생성.
롤백 가능 여부를 사전에 검증.
"""
import json, subprocess, sys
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


def _detect_platform(feature_dir: Path) -> str:
    """배포 플랫폼 감지."""
    deploy_dir = feature_dir / 'code' / 'deployment'
    if (deploy_dir / 'docker-compose.yml').exists(): return 'docker-compose'
    if (ROOT / 'fly.toml').exists(): return 'fly.io'
    if (ROOT / 'render.yaml').exists(): return 'render'
    if (ROOT / 'vercel.json').exists(): return 'vercel'
    return 'custom'


def _check_rollback_prerequisites(feature_dir: Path) -> list:
    """롤백 전제조건 확인."""
    issues = []
    # git 히스토리 확인
    try:
        r = subprocess.run(['git', '-C', str(ROOT), 'log', '--oneline', '-2'],
                           capture_output=True, text=True, encoding='utf-8', timeout=10)
        if r.returncode != 0 or len(r.stdout.strip().splitlines()) < 2:
            issues.append({'type': 'NO_GIT_HISTORY', 'severity': 'HIGH',
                           'fix': 'Need at least 2 commits to rollback'})
    except Exception:
        issues.append({'type': 'GIT_NOT_AVAILABLE', 'severity': 'MEDIUM',
                       'fix': 'Git not available -- manual rollback required'})

    # docker-compose 확인
    deploy_dir = feature_dir / 'code' / 'deployment'
    if not (deploy_dir / 'docker-compose.yml').exists():
        issues.append({'type': 'NO_DEPLOY_CONFIG', 'severity': 'MEDIUM',
                       'fix': 'No docker-compose.yml -- add deployment configuration'})

    # health endpoint 확인
    main_py = _load(feature_dir / 'code/backend/main.py')
    if '/health' not in main_py:
        issues.append({'type': 'NO_HEALTH_ENDPOINT', 'severity': 'HIGH',
                       'fix': 'Add /health endpoint to verify rollback success'})

    return issues


def _generate_rollback_plan(feature_dir: Path, platform: str) -> dict:
    """플랫폼별 롤백 계획 생성."""
    plans = {
        'docker-compose': {
            'steps': [
                '1. docker-compose -f code/deployment/docker-compose.yml down',
                '2. git revert HEAD --no-edit',
                '3. docker-compose -f code/deployment/docker-compose.yml build',
                '4. docker-compose -f code/deployment/docker-compose.yml up -d',
                '5. curl http://localhost:8000/health  # 검증',
            ],
            'estimated_time': '2-5분',
            'automated': True,
        },
        'fly.io': {
            'steps': [
                '1. fly releases list  # 이전 버전 확인',
                '2. fly deploy --image <previous-image>',
                '3. fly status  # 배포 상태 확인',
                '4. curl https://<app>.fly.dev/health  # 검증',
            ],
            'estimated_time': '3-7분',
            'automated': False,
        },
        'custom': {
            'steps': [
                '1. git revert HEAD --no-edit',
                '2. git push origin main',
                '3. 배포 스크립트 재실행',
                '4. /health 엔드포인트 확인',
            ],
            'estimated_time': '5-15분',
            'automated': False,
        },
    }
    return plans.get(platform, plans['custom'])


def run(feature_dir: Path) -> dict:
    platform   = _detect_platform(feature_dir)
    issues     = _check_rollback_prerequisites(feature_dir)
    plan       = _generate_rollback_plan(feature_dir, platform)

    critical   = sum(1 for i in issues if i['severity'] == 'HIGH')
    gate_pass  = critical == 0

    # 롤백 계획을 RUNBOOK.md에 추가
    runbook_path = feature_dir / 'RUNBOOK.md'
    if runbook_path.exists():
        existing = runbook_path.read_text(encoding='utf-8', errors='replace')
        rollback_section = '\n## 8. 롤백 계획 (자동 생성)\n\n'
        rollback_section += f'**플랫폼:** {platform}  \n'
        rollback_section += f'**예상 소요시간:** {plan["estimated_time"]}  \n'
        rollback_section += f'**자동화 가능:** {"예" if plan["automated"] else "아니오"}  \n\n'
        rollback_section += '```bash\n'
        for step in plan['steps']:
            rollback_section += f'{step}\n'
        rollback_section += '```\n'
        if '## 8.' not in existing:
            runbook_path.write_text(existing + rollback_section, encoding='utf-8')

    report = {
        'gate_pass':  gate_pass,
        'platform':   platform,
        'plan':       plan,
        'issues':     issues,
        'rollback_ready': gate_pass,
        'timestamp':  datetime.now().isoformat(),
    }
    (feature_dir / 'ops-rollback-plan.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Rollback Plan: {"[PASS]" if r["gate_pass"] else "[WARN]"} | Platform: {r["platform"]} | Ready: {r["rollback_ready"]}')
    for step in r['plan']['steps'][:3]:
        print(f'  {step}')
    for i in r['issues'][:3]:
        print(f'  [{i["severity"]}] {i["type"]}: {i["fix"][:60]}')
    sys.exit(0 if r['gate_pass'] else 1)

if __name__ == '__main__': main()
