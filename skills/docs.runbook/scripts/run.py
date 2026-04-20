#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
docs.runbook -- 운영 런북 자동 생성.
파이프라인 결과 + 코드 분석으로 운영 런북 자동 생성.
장애 대응, 배포 절차, 롤백 방법을 문서화.
"""
import json, re, sys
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


def _extract_endpoints(code: str) -> list:
    return [(m.group(1).upper(), m.group(2))
            for m in re.finditer(r'@app\.(get|post|put|delete)\s*\(\s*["\']([^"\']+)["\']', code)]


def _generate_runbook(feature_dir: Path) -> str:
    """운영 런북 마크다운 생성."""
    feature_name = feature_dir.name
    pipe_report  = _load(feature_dir / 'pipeline-report.json')
    main_py      = _load(feature_dir / 'code/backend/main.py')
    openapi      = _load(feature_dir / 'openapi.json')
    scores       = pipe_report.get('scores', {}) if pipe_report else {}
    endpoints    = _extract_endpoints(main_py) if main_py else []
    domain       = _load(feature_dir / 'context.analysis.json').get('domain', 'general')

    now = datetime.now().strftime('%Y-%m-%d')
    md  = f'# {feature_name} — 운영 런북\n\n'
    md += f'**생성일:** {now}  \n'
    md += f'**도메인:** {domain}  \n'
    md += f'**자동 생성:** Vision OS docs.runbook\n\n'
    md += '---\n\n'

    # 1. 서비스 개요
    md += '## 1. 서비스 개요\n\n'
    md += f'| 항목 | 값 |\n|------|----|\n'
    md += f'| Feature | {feature_name} |\n'
    md += f'| Domain | {domain} |\n'
    md += f'| PRD Score | {scores.get("prd", "N/A")}/100 |\n'
    md += f'| Security Score | {scores.get("security", "N/A")}/100 |\n'
    md += f'| Test Coverage | {scores.get("coverage", "N/A")}% |\n\n'

    # 2. 엔드포인트 목록
    md += '## 2. API 엔드포인트\n\n'
    if endpoints:
        md += '| Method | Path | 설명 |\n|--------|------|------|\n'
        for method, path in endpoints[:20]:
            desc = 'Health check' if path == '/health' else f'{method} {path}'
            md += f'| {method} | `{path}` | {desc} |\n'
    else:
        md += '_엔드포인트 정보 없음_\n'
    md += '\n'

    # 3. 헬스체크
    md += '## 3. 헬스체크\n\n'
    md += '```bash\n'
    md += '# 서비스 상태 확인\n'
    md += 'curl http://localhost:8000/health\n\n'
    md += '# 예상 응답\n'
    md += '{"status": "ok"}\n'
    md += '```\n\n'

    # 4. 배포 절차
    md += '## 4. 배포 절차\n\n'
    md += '```bash\n'
    md += '# 1. 코드 빌드\n'
    md += 'docker-compose -f code/deployment/docker-compose.yml build\n\n'
    md += '# 2. 테스트 실행\n'
    md += 'pytest tests/ -v --cov=code/backend\n\n'
    md += '# 3. 배포\n'
    md += 'docker-compose -f code/deployment/docker-compose.yml up -d\n\n'
    md += '# 4. 헬스체크\n'
    md += 'curl http://localhost:8000/health\n'
    md += '```\n\n'

    # 5. 롤백 절차
    md += '## 5. 롤백 절차\n\n'
    md += '```bash\n'
    md += '# 이전 버전으로 롤백\n'
    md += 'docker-compose -f code/deployment/docker-compose.yml down\n'
    md += 'git revert HEAD\n'
    md += 'docker-compose -f code/deployment/docker-compose.yml up -d\n'
    md += '```\n\n'

    # 6. 장애 대응
    md += '## 6. 장애 대응\n\n'
    md += '| 증상 | 원인 | 조치 |\n|------|------|------|\n'
    md += '| 500 Internal Server Error | 코드 오류 | 로그 확인: `docker logs <container>` |\n'
    md += '| 401 Unauthorized | JWT 만료/오류 | 토큰 재발급 |\n'
    md += '| DB connection refused | DB 미실행 | `docker-compose up db` |\n'
    md += '| 응답 지연 | N+1 쿼리 | DB 쿼리 최적화 |\n\n'

    # 7. 모니터링
    md += '## 7. 모니터링\n\n'
    md += '```bash\n'
    md += '# Prometheus 메트릭\n'
    md += 'curl http://localhost:8000/metrics\n\n'
    md += '# 로그 확인\n'
    md += 'docker logs -f <container_name>\n'
    md += '```\n\n'

    md += '---\n'
    md += f'_자동 생성: Vision OS docs.runbook | {now}_\n'
    return md


def run(feature_dir: Path) -> dict:
    runbook_md = _generate_runbook(feature_dir)
    runbook_path = feature_dir / 'RUNBOOK.md'
    runbook_path.write_text(runbook_md, encoding='utf-8')

    report = {
        'gate_pass':    True,
        'runbook_path': str(runbook_path.relative_to(ROOT)),
        'sections':     7,
        'timestamp':    datetime.now().isoformat(),
    }
    (feature_dir / 'docs-runbook.json').write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    return report


def main():
    fd = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not fd.is_absolute(): fd = ROOT / fd
    r = run(fd)
    print(f'Runbook: [PASS] | Generated: {r["runbook_path"]} | Sections: {r["sections"]}')
    sys.exit(0)

if __name__ == '__main__': main()
