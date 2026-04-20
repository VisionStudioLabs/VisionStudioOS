#!/usr/bin/env python3
"""
Vision OS CLI -- Cross-platform (Windows/Mac/Linux)
gstack Sprint: Think -> Plan -> Build -> Review -> Test -> Ship -> Reflect
Usage: python .vision/bin/vision.py <command> [args]
"""
import sys
import os
import json
import subprocess
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).parent.parent.parent
VISION_DIR = ROOT / '.vision'
FEATURES_DIR = ROOT / 'features'
SKILLS_DIR = ROOT / 'skills'
SCRIPTS_DIR = VISION_DIR / 'scripts'
TEMPLATES_DIR = VISION_DIR / 'templates'
RUNS_DIR = VISION_DIR / 'runs'
KNOWLEDGE_FILE = VISION_DIR / 'learn' / 'knowledge.json'
# 6.1.87: stale learning confidence decay (per-day multiplier)
_LEARN_DECAY_PER_DAY = 0.995


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def die(msg: str):
    print(f'[ERROR] {msg}', file=sys.stderr)
    sys.exit(1)


def _suggest_next_action(feature_dir: Path, phase: str) -> None:
    """gstack-style 다음 단계 힌트 (Reflect: retro / learn / canary)."""
    try:
        rel = feature_dir.relative_to(ROOT)
    except ValueError:
        rel = feature_dir
    rel_s = rel.as_posix()
    py = sys.executable
    base = f"{py} .vision/bin/vision.py"
    tips = {
        "normalize": f"[hint] Next: {base} run-pipeline {rel_s}",
        "auto": f"[hint] After pipeline: {base} gate {rel_s}",
        "auto_done": f"[hint] Next: {base} gate {rel_s}  (then ship / retro)",
        "gate": f"[hint] Next: {base} ship {rel_s}  OR  {base} retro --global",
        "autoplan": f"[hint] Next: {base} auto {rel_s}  (normalize + pipeline)",
        "retro": f"[hint] Next: {base} learn list  (session learning)",
        "canary": f"[hint] Next: {base} status  (Review Readiness)",
        "ship": f"[hint] Next: {base} canary {rel_s} --url http://127.0.0.1:8000",
        "multi": "[hint] Review each feature's pipeline-report.json under features/",
    }
    print(tips.get(phase, f"[hint] Next: {base} gate {rel_s}"))


def _run_pipeline_rc(feature_dir: Path) -> int:
    pipeline = SCRIPTS_DIR / 'pipeline.py'
    if not pipeline.exists():
        die(f'pipeline.py not found: {pipeline}')
    return subprocess.run(
        [sys.executable, str(pipeline), str(feature_dir)],
        cwd=str(ROOT),
    ).returncode


def run_pipeline(feature_dir: Path):
    sys.exit(_run_pipeline_rc(feature_dir))


def _fill_template(template_text: str, feat_id: str, slug: str, desc: str) -> str:
    """--desc 기반으로 템플릿 {{PLACEHOLDER}} 최소 치환"""
    title = slug.replace('-', ' ').title()
    replacements = {
        '{{TITLE}}': title,
        '{{WHAT}}': desc or f'{title} 구현',
        '{{WHY_WORLD_CLASS}}': f'World-class {title} -- 최고 품질, 최고 성능',
        '{{IMPACT}}': '1M+ 사용자, 99.99% 가용성, 비즈니스 가치 극대화',
        '{{PROBLEM}}': f'{title} 관련 핵심 문제 해결',
        '{{MARKET_SIZE}}': 'TBD -- 시장 조사 필요',
        '{{PAIN_1}}': '기존 솔루션의 성능 한계',
        '{{PAIN_2}}': '높은 운영 비용',
        '{{PAIN_3}}': '확장성 부족',
        '{{PERSONA_1_NAME}}': 'Primary User',
        '{{PERSONA_1_ROLE}}': '핵심 사용자',
        '{{PERSONA_1_GOAL}}': f'{title} 핵심 기능 활용',
        '{{PERSONA_1_PAIN}}': '현재 솔루션의 불편함',
        '{{PERSONA_2_NAME}}': 'Admin',
        '{{PERSONA_2_ROLE}}': '시스템 관리자',
        '{{PERSONA_2_GOAL}}': '안정적 운영 및 모니터링',
        '{{PERSONA_2_PAIN}}': '수동 관리 비용 과다',
        '{{USER_TYPE}}': 'user',
        '{{ACTION}}': '핵심 기능을 사용하기를',
        '{{BENEFIT}}': '목표를 달성할 수 있다',
        '{{AC_1}}': '기능이 정상 동작한다',
        '{{AC_2}}': '응답 시간 < 200ms',
        '{{REQ_P0_1}}': '핵심 API 구현',
        '{{REQ_P0_2}}': '사용자 인증/인가 (JWT)',
        '{{REQ_P0_3}}': '데이터 CRUD',
        '{{REQ_P0_4}}': '에러 처리 및 로깅',
        '{{REQ_P0_5}}': 'Health check 엔드포인트',
        '{{REQ_P1_1}}': '성능 최적화 (캐싱)',
        '{{REQ_P1_2}}': '모니터링 대시보드',
        '{{REQ_P1_3}}': '알림 시스템',
        '{{REQ_P2_1}}': '고급 분석 기능',
        '{{REQ_P2_2}}': '다국어 지원',
        '{{METRIC_1}}': 'API 응답 시간',
        '{{BASELINE_1}}': '-',
        '{{TARGET_1}}': '<200ms',
        '{{WORLD_CLASS_1}}': '<50ms',
        '{{METRIC_2}}': '동시 사용자',
        '{{BASELINE_2}}': '-',
        '{{TARGET_2}}': '10,000',
        '{{WORLD_CLASS_2}}': '100,000',
        '{{METRIC_3}}': 'Test Coverage',
        '{{BASELINE_3}}': '-',
        '{{TARGET_3}}': '80%',
        '{{WORLD_CLASS_3}}': '95%',
        '{{BACKEND}}': 'FastAPI (Python)',
        '{{BACKEND_REASON}}': '비동기 처리, 고성능, WebSocket 지원',
        '{{FRONTEND}}': 'React',
        '{{FRONTEND_REASON}}': '컴포넌트 재사용성, 생태계',
        '{{DATABASE}}': 'PostgreSQL',
        '{{DATABASE_REASON}}': '관계형 데이터, ACID 보장',
        '{{CACHE}}': 'Redis',
        '{{CACHE_REASON}}': '세션, 캐싱, 실시간 카운터',
        '{{QUEUE}}': 'Celery + Redis',
        '{{QUEUE_REASON}}': '비동기 작업 처리',
        '{{STORAGE}}': 'MinIO (S3 호환)',
        '{{STORAGE_REASON}}': '오브젝트 스토리지 표준',
        '{{ARCHITECTURE_DIAGRAM}}': f'[Client] -> [API Gateway] -> [{title} Service]\n                                      |\n                              [PostgreSQL] [Redis]',
        '{{COMPONENT_1}}': 'API Service',
        '{{COMPONENT_1_DESC}}': '핵심 비즈니스 로직 처리',
        '{{COMPONENT_2}}': 'Database Layer',
        '{{COMPONENT_2_DESC}}': '데이터 영속성 관리',
        '{{COMPONENT_3}}': 'Cache Layer',
        '{{COMPONENT_3_DESC}}': '성능 최적화',
        '{{FLOW_1}}': 'Client -> API -> Database',
        '{{FLOW_2}}': 'API -> Cache -> Response',
        '{{FLOW_3}}': 'Background -> Queue -> Worker',
        '{{AUTH_METHOD}}': 'JWT (Access 15분 + Refresh 7일)',
        '{{AUTHZ_METHOD}}': 'RBAC (user/admin)',
        '{{COMPLIANCE_1}}': 'GDPR: 사용자 데이터 삭제 요청 처리',
        '{{COMPLIANCE_2}}': '데이터 보존 정책 준수',
        '{{NORMAL_USERS}}': '10,000',
        '{{NORMAL_RT}}': '100',
        '{{NORMAL_RPS}}': '5,000',
        '{{PEAK_USERS}}': '100,000',
        '{{PEAK_RT}}': '200',
        '{{PEAK_RPS}}': '50,000',
        '{{STRESS_USERS}}': '1,000,000',
        '{{STRESS_RT}}': '500',
        '{{STRESS_RPS}}': '500,000',
        '{{SCALE_STRATEGY}}': 'Kubernetes HPA (CPU 70% 기준 자동 스케일링)',
        '{{AVAILABILITY}}': '99.99',
        '{{DOWNTIME_PER_YEAR}}': '52분/년',
        '{{RISK_1}}': '서버 과부하',
        '{{PROB_1}}': 'Medium',
        '{{IMPACT_1}}': 'High',
        '{{MITIGATION_1}}': '자동 스케일링 + 로드밸런서',
        '{{RISK_2}}': '데이터 손실',
        '{{PROB_2}}': 'Low',
        '{{IMPACT_2}}': 'Critical',
        '{{MITIGATION_2}}': '자동 백업 + 복구 절차',
        '{{RISK_3}}': '보안 침해',
        '{{PROB_3}}': 'Low',
        '{{IMPACT_3}}': 'High',
        '{{MITIGATION_3}}': 'OWASP Top 10 대응 + 정기 감사',
        '{{REVENUE_MODEL}}': 'SaaS 구독 모델',
        '{{Y1_USERS}}': '10K',
        '{{Y1_REVENUE}}': '$100K',
        '{{Y1_COST}}': '$80K',
        '{{Y1_ROI}}': '25%',
        '{{Y2_USERS}}': '100K',
        '{{Y2_REVENUE}}': '$1M',
        '{{Y2_COST}}': '$400K',
        '{{Y2_ROI}}': '150%',
        '{{Y3_USERS}}': '500K',
        '{{Y3_REVENUE}}': '$5M',
        '{{Y3_COST}}': '$1M',
        '{{Y3_ROI}}': '400%',
        '{{ROI_5Y}}': '800',
        '{{BREAKEVEN}}': 'Month 10',
        '{{COMPETITIVE_ADVANTAGE}}': '오픈소스 기반 $0 라이선스 + Vision OS 자동 생성으로 개발 비용 95% 절감',
    }
    result = template_text
    for k, v in replacements.items():
        result = result.replace(k, v)
    return result


# ── 6.1.79: YC-style product reframing (gstack /office-hours) ────────────────

def _yc_reframe(slug: str, desc: str, mode: str = 'startup') -> None:
    """6.1.79: startup/builder 모드 + effort estimates.
    startup -- 6 forcing questions (YC partner style)
    builder -- generative questions (hackathon/side-project)
    """
    title = slug.replace('-', ' ').title()
    desc_lower = (desc or '').lower()

    print('')
    print('  +' + '=' * 66 + '+')
    if mode == 'startup':
        print('  |' + 'YC OFFICE HOURS -- Startup Mode (gstack /office-hours)'.center(66) + '|')
    else:
        print('  |' + 'YC OFFICE HOURS -- Builder Mode (gstack /office-hours)'.center(66) + '|')
    print('  +' + '=' * 66 + '+')

    if mode == 'startup':
        print(f'  Before writing code, answer these 6 questions:')
        print(f'')
        print(f'  [1] DEMAND REALITY')
        print(f'      Who specifically asked for this? Name one person.')
        print(f'      (Not "developers" -- a real human with a real problem)')
        print(f'')
        print(f'  [2] STATUS QUO')
        print(f'      What do they do TODAY without {title}?')
        print(f'      (If the answer is "nothing", that is a red flag)')
        print(f'')
        print(f'  [3] DESPERATE SPECIFICITY')
        print(f'      How bad is the pain? Would they pay $100/mo to fix it?')
        print(f'      (Vitamins vs painkillers)')
        print(f'')
        print(f'  [4] NARROWEST WEDGE')
        print(f'      What is the ONE thing that must work perfectly on day 1?')
        print(f'      (Everything else is v2)')
        print(f'')
        print(f'  [5] OBSERVATION & SURPRISE')
        print(f'      What did you learn from watching real users that surprised you?')
        print(f'      (If you have not watched anyone use it, that is the problem)')
        print(f'')
        print(f'  [6] FUTURE FIT')
        print(f'      In 3 years, why does {title} win vs a well-funded competitor?')
        print(f'      (Network effects? Data moat? Distribution? Switching cost?)')
    else:
        print(f"  Let's find the coolest version of {title}!")
        print(f'')
        print(f'  [1] WHOA FACTOR')
        print(f'      What would make someone say "whoa" when they first see it?')
        print(f'')
        print(f'  [2] FASTEST SHAREABLE')
        print(f'      What is the fastest path to something you can share with friends?')
        print(f'')
        print(f'  [3] HIDDEN SUPERPOWER')
        print(f'      What can {title} do that nothing else can?')
        print(f'')
        print(f'  [4] FUN CONSTRAINT')
        print(f'      If you had to ship in 48 hours, what would you cut?')
        print(f'      (That thing you cut is probably not the core)')

    scope_signals = ['and', 'also', 'plus', 'with', 'including', 'as well']
    scope_signal = sum(1 for s in scope_signals if s in desc_lower) >= 2
    if scope_signal:
        print(f'')
        print(f'  [WARN] Scope signal in your description -- consider: what is the ONE thing?')
        print(f'  Tip: "X and Y and Z" usually means you have not found the core yet.')

    print(f'')
    print(f'  [IMPLEMENTATION ALTERNATIVES]')
    print(f'  +' + '-' * 66 + '+')
    print(f'  | {"Approach":<18} {"Scope":<28} {"Effort":<18} |')
    print(f'  +' + '-' * 66 + '+')
    print(f'  | {"A: Narrowest Wedge":<18} {"Core feature only, ships fast":<28} {"S  ~1d CC / ~1wk":<18} |')
    print(f'  | {"B: Selective":<18} {"Core + 1 key integration":<28} {"M  ~3d CC / ~3wk":<18} |')
    print(f'  | {"C: Full Vision":<18} {"Everything in the PRD":<28} {"L  ~1wk CC / ~2mo":<18} |')
    print(f'  +' + '-' * 66 + '+')
    print(f'  Recommendation: Start with A. Learn from real usage. B comes naturally in week 2.')
    print(f'  (CC = Claude Code estimate | human = solo developer estimate)')
    print(f'')
    print(f'  +' + '=' * 66 + '+')
    print(f'')


    # A4: Save yc-reframe output to file for downstream skills
    # gstack: design doc feeds into every downstream skill
    # feat_dir is not available here -- caller saves after feat_dir is created
    # Return scope_signal so cmd_new_feature can save yc-reframe.json
    return {'title': title, 'mode': mode, 'scope_signal': scope_signal, 'recommended_approach': 'A'}


# ── cmd_new_feature ───────────────────────────────────────────────────────────

def cmd_new_feature(args):
    """vision new-feature <FEAT-ID> <slug> [--desc "설명"] [--mode startup|builder]"""
    if len(args) < 2:
        die('Usage: vision new-feature <FEAT-ID> <slug> [--desc "설명"] [--mode startup|builder]')
    feat_id, slug = args[0], args[1]

    desc = ''
    mode = 'startup'
    if '--desc' in args:
        idx = args.index('--desc')
        if idx + 1 < len(args):
            desc = args[idx + 1]
    if '--mode' in args:
        idx = args.index('--mode')
        if idx + 1 < len(args):
            mode = args[idx + 1]

    # 6.1.79: YC-style product reframing before any code
    yc_result = _yc_reframe(slug, desc, mode)

    feat_dir = FEATURES_DIR / f'{feat_id}-{slug}'
    if feat_dir.exists():
        die(f'Already exists: {feat_dir}')
    feat_dir.mkdir(parents=True)

    # A4: Save yc-reframe.json for downstream skills (autoplan, design.consultation)
    yc_doc = feat_dir / 'yc-reframe.json'
    yc_doc.write_text(json.dumps({
        'feat_id': feat_id, 'slug': slug, 'title': slug.replace('-', ' ').title(),
        'mode': mode, 'desc': desc,
        'scope_signal': yc_result.get('scope_signal', False),
        'recommended_approach': yc_result.get('recommended_approach', 'A'),
        'timestamp': utc_now(),
    }, indent=2, ensure_ascii=False), encoding='utf-8')

    title = slug.replace('-', ' ').title()

    generator = SKILLS_DIR / 'prd.generate' / 'scripts' / 'generate.py'
    if generator.exists():
        result = subprocess.run(
            [sys.executable, str(generator), str(feat_dir), title, desc or title],
            cwd=str(ROOT), capture_output=True, text=True,
            encoding='utf-8', errors='replace'
        )
        print(result.stdout.strip())
        if result.returncode != 0:
            print('[WARN] prd.generate failed, falling back to template')
            _fallback_template(feat_dir, feat_id, slug, desc)
    else:
        _fallback_template(feat_dir, feat_id, slug, desc)

    normalize = SKILLS_DIR / 'prd.normalize' / 'scripts' / 'normalize.py'
    if normalize.exists():
        for attempt in range(1, 4):
            r = subprocess.run(
                [sys.executable, str(normalize), str(feat_dir)],
                cwd=str(ROOT), capture_output=True, text=True,
                encoding='utf-8', errors='replace'
            )
            output = r.stdout.strip()
            print(f'[normalize #{attempt}] {output[:120]}')
            if 'Score: 100' in output or ('GREEN' in output and 'Score: 100' in output):
                break
            if attempt == 3:
                print('[WARN] normalize did not reach 100 -- review feature.spec.md')

    print(f'\n[OK] Feature ready: {feat_dir}')
    try:
        rel = feat_dir.relative_to(ROOT)
    except ValueError:
        rel = feat_dir
    print(f'Next: {sys.executable} .vision/bin/vision.py auto {rel.as_posix()}')
    _suggest_next_action(feat_dir, 'normalize')


def _fallback_template(feat_dir, feat_id, slug, desc):
    template = TEMPLATES_DIR / 'feature.spec.md'
    if template.exists():
        filled = _fill_template(
            template.read_text(encoding='utf-8', errors='replace'),
            feat_id, slug, desc
        )
        (feat_dir / 'feature.spec.md').write_text(filled, encoding='utf-8')
    else:
        (feat_dir / 'feature.spec.md').write_text(
            f'# Title\n{slug.replace("-", " ").title()}\n\n## Purpose\n{desc}\n\n'
            f'## Goals\n- Goal 1\n\n## Requirements\n\n## Success Criteria\n',
            encoding='utf-8'
        )


# ── cmd_auto ──────────────────────────────────────────────────────────────────

def cmd_auto(args):
    """vision auto <feature_dir> -- normalize + pipeline (full flow)"""
    if not args:
        die('Usage: vision auto <feature_dir>')
    feature_dir = Path(args[0])
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir
    if not feature_dir.exists():
        die(f'Feature dir not found: {feature_dir}')
    if not (feature_dir / 'feature.spec.md').exists():
        die(f'feature.spec.md not found in {feature_dir}')

    print('[1/2] Running prd.normalize...')
    normalize = SKILLS_DIR / 'prd.normalize' / 'scripts' / 'normalize.py'
    if normalize.exists():
        result = subprocess.run(
            [sys.executable, str(normalize), str(feature_dir)],
            cwd=str(ROOT)
        )
        if result.returncode != 0:
            die('prd.normalize failed')

    print('[2/2] Running pipeline...')
    rc = _run_pipeline_rc(feature_dir)
    if rc != 0:
        sys.exit(rc)
    _suggest_next_action(feature_dir, 'auto_done')
    sys.exit(0)


# ── cmd_normalize ─────────────────────────────────────────────────────────────

def cmd_normalize(args):
    """vision normalize <feature_dir>"""
    if not args:
        die('Usage: vision normalize <feature_dir>')
    feature_dir = Path(args[0])
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir
    normalize = SKILLS_DIR / 'prd.normalize' / 'scripts' / 'normalize.py'
    if not normalize.exists():
        die(f'normalize.py not found: {normalize}')
    result = subprocess.run(
        [sys.executable, str(normalize), str(feature_dir)],
        cwd=str(ROOT)
    )
    _suggest_next_action(feature_dir, 'normalize')
    sys.exit(result.returncode)


# ── cmd_gate ──────────────────────────────────────────────────────────────────

def cmd_gate(args):
    """vision gate [feature_dir]"""
    gate = SCRIPTS_DIR / 'gate.py'
    if not gate.exists():
        die(f'gate.py not found: {gate}')
    if args:
        feature_dir = Path(args[0])
        if not feature_dir.is_absolute():
            feature_dir = ROOT / feature_dir
        result = subprocess.run(
            [sys.executable, str(gate), str(feature_dir)], cwd=str(ROOT)
        )
        _suggest_next_action(feature_dir, 'gate')
    else:
        result = subprocess.run([sys.executable, str(gate)], cwd=str(ROOT))
    sys.exit(result.returncode)


# ── cmd_run_pipeline ──────────────────────────────────────────────────────────

def cmd_run_pipeline(args):
    """vision run-pipeline <feature_dir>"""
    if not args:
        die('Usage: vision run-pipeline <feature_dir>')
    feature_dir = Path(args[0])
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir
    run_pipeline(feature_dir)


# ── cmd_status (6.1.58: Review Readiness Dashboard) ──────────────────────────

def cmd_status(args):
    """vision status -- gstack Review Readiness Dashboard."""
    features = sorted(FEATURES_DIR.iterdir()) if FEATURES_DIR.exists() else []
    if not features:
        print('No features found.')
        return

    print('=' * 110)
    print('VISION OS -- Review Readiness Dashboard (gstack Sprint)')
    print('=' * 110)
    print(f'{"Feature":<35} {"PRD":>5} {"CEO":>5} {"Eng":>5} {"Design":>7} {"Pipeline":>10} {"Cov":>5} {"Contract":>10} {"Canary":>8}')
    print('-' * 110)

    total_pass = total_fail = 0
    for f in features:
        if not f.is_dir():
            continue
        has_spec = (f / 'feature.spec.md').exists()
        pipeline_status = '--'
        cov_str = '--'
        contract_str = '--'
        canary_str = '--'

        # PRD score
        prd_status = 'OK' if has_spec else 'MISS'
        prd_report = f / 'feature.prd.report.json'
        if prd_report.exists():
            try:
                prd_data = json.loads(prd_report.read_text(encoding='utf-8', errors='replace'))
                prd_status = str(prd_data.get('score', 0))
            except Exception:
                pass

        # CEO review
        ceo_status = '--'
        if (f / 'quality-report.json').exists():
            ceo_status = 'OK'

        # Eng review
        eng_status = '--'
        eng_report = f / 'dev.eng-review.json'
        if eng_report.exists():
            try:
                eng_data = json.loads(eng_report.read_text(encoding='utf-8', errors='replace'))
                eng_status = 'OK' if eng_data.get('gate_pass') else 'WARN'
            except Exception:
                eng_status = 'OK'

        # Design review
        design_status = '--'
        design_report = f / 'design.plan-review.json'
        if design_report.exists():
            try:
                d_data = json.loads(design_report.read_text(encoding='utf-8', errors='replace'))
                design_status = 'OK' if d_data.get('gate_pass') else 'WARN'
            except Exception:
                design_status = 'OK'

        # Pipeline
        if (f / 'pipeline-report.json').exists():
            try:
                data = json.loads((f / 'pipeline-report.json').read_text(encoding='utf-8', errors='replace'))
                ok = data.get('pipeline_success')
                pipeline_status = 'PASS' if ok else 'FAIL'
                if ok:
                    total_pass += 1
                else:
                    total_fail += 1
                cov = data.get('scores', {}).get('coverage', 0)
                cov_str = f'{cov}%' if cov else '--'
            except Exception:
                pipeline_status = 'ERR'

        # Sprint contract
        contract_file = f / 'sprint-contract.json'
        if contract_file.exists():
            try:
                contract = json.loads(contract_file.read_text(encoding='utf-8', errors='replace'))
                contract_str = contract.get('contract_status', 'proposed').upper()[:8]
            except Exception:
                contract_str = 'ERR'

        # Canary
        canary_log = f / '.canary-log.json'
        if canary_log.exists():
            try:
                logs = json.loads(canary_log.read_text(encoding='utf-8', errors='replace'))
                if logs:
                    canary_str = 'STABLE' if logs[-1].get('pass') else 'WARN'
            except Exception:
                canary_str = 'ERR'

        print(f'{f.name:<35} {prd_status:>5} {ceo_status:>5} {eng_status:>5} {design_status:>7} {pipeline_status:>10} {cov_str:>5} {contract_str:>10} {canary_str:>8}')

    print('-' * 110)
    print(f'Total: {total_pass} PASS, {total_fail} FAIL, {len([x for x in features if x.is_dir()])} features')
    print()
    print('Reviews: CEO=orch.evaluate_quality  Eng=dev.eng-review  Design=design.plan-review')
    print('Sprint:  Think->Plan->Build->Review->Test->Ship->Reflect')
    print('Tip:     run pipeline + gate on each feature; use feature JSON reports as evidence.')


def _resolve_feature_arg(arg: str) -> Path:
    p = Path(arg)
    if not p.is_absolute():
        p = ROOT / p
    return p


def _skill_script(skill_dir_name: str, script: str = 'run.py') -> Path:
    return SKILLS_DIR / skill_dir_name / 'scripts' / script


def _run_skill_argv(skill_dir_name: str, script: str, argv_tail: list) -> int:
    script_path = _skill_script(skill_dir_name, script)
    if not script_path.exists():
        die(f'Missing skill script: {script_path}')
    return subprocess.run(
        [sys.executable, str(script_path)] + argv_tail,
        cwd=str(ROOT),
    ).returncode


def _load_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8', errors='replace'))
    except Exception:
        return {}


def _auto_resolve_decision(feature_dir: Path) -> dict:
    """Evidence-only resolution + gstack 6.1.64 principle flags (file-backed)."""
    sprint = _load_json(feature_dir / 'sprint-contract.json')
    pipe = _load_json(feature_dir / 'pipeline-report.json')
    prd = _load_json(feature_dir / 'feature.prd.report.json')
    kdata = _load_json(KNOWLEDGE_FILE)
    retro = _load_json(VISION_DIR / 'learn' / 'retro-insights.json')
    score = float(prd.get('score') or 0)
    sec_score = pipe.get('scores', {}).get('security')
    if sec_score is None:
        sec_score = 100
    try:
        sec_n = max(0, 100 - int(sec_score))
    except Exception:
        sec_n = 0
    past = [x for x in kdata.get('autoplan_decisions', []) if x.get('feature') == feature_dir.name]
    principles = {
        'completeness': score >= 80,
        'patterns': len(kdata.get('confirmed_false_positives', [])) > 0,
        'reversible': True,
        'past_choice': len(past) > 0,
        'defer_ambiguous': 60 <= score < 80,
        'escalate_security': sec_n > 20,
    }
    taste_decisions = []
    if principles['defer_ambiguous']:
        taste_decisions.append('PRD not GREEN: narrow scope or expand PRD before shipping.')
    if principles['escalate_security']:
        taste_decisions.append('Security score low: review security.scan + gate before merge.')
    out: dict = {
        'sprint_verdict': sprint.get('evaluator_verdict', ''),
        'pipeline_success': pipe.get('pipeline_success'),
        'prd_score': prd.get('score'),
        'principles': principles,
        'taste_decisions': taste_decisions,
        'has_retro_insights': bool(retro.get('timestamp')),
        'next_actions': [],
    }
    if retro.get('timestamp'):
        out['retro_snapshot'] = {
            'batting': retro.get('batting_label'),
            'pass_rate': retro.get('pass_rate_last_10'),
        }
    if sprint.get('evaluator_verdict') and sprint['evaluator_verdict'] != 'approved':
        out['next_actions'].append('Address sprint-contract evaluator feedback, then re-run pipeline.')
    if pipe and not pipe.get('pipeline_success'):
        out['next_actions'].append('Fix pipeline failures; see pipeline-report.json stages.')
    if score < 80:
        out['next_actions'].append('Raise PRD score (normalize); target GREEN >= 80.')
    if not out['next_actions']:
        out['next_actions'].append('Proceed: vision auto or vision run-pipeline as needed.')
    return out


def _save_autoplan_decision(feature_dir: Path, resolved: dict, step_results: list) -> None:
    """Evidence: autoplan-decision.json + append knowledge autoplan_decisions (prefer past choice)."""
    payload = {
        'timestamp': utc_now(),
        'feature_dir': str(feature_dir),
        'steps': step_results,
        'resolved': resolved,
    }
    ap_path = feature_dir / 'autoplan-decision.json'
    ap_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'[autoplan] Wrote {ap_path}')
    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)
    kd = _load_json(KNOWLEDGE_FILE)
    hist = kd.setdefault('autoplan_decisions', [])
    hist.append({
        'timestamp': utc_now(),
        'feature': feature_dir.name,
        'summary': resolved.get('next_actions', [])[:3],
    })
    kd['autoplan_decisions'] = hist[-50:]
    KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')


# ── cmd_retro (gstack Reflect) ────────────────────────────────────────────────

def _retro_git_contributors() -> list:
    out = []
    try:
        r = subprocess.run(
            ['git', '-C', str(ROOT), 'log', '--since=7.days ago', '--format=%an'],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60,
        )
        authors = [ln.strip() for ln in (r.stdout or '').splitlines() if ln.strip()]
        counts = {}
        for a in authors:
            counts[a] = counts.get(a, 0) + 1
        out = sorted(counts.items(), key=lambda x: -x[1])[:5]
    except Exception:
        pass
    return [{'name': n, 'commits': c} for n, c in out]


def _retro_test_ratio_from_git():
    try:
        r = subprocess.run(
            ['git', '-C', str(ROOT), 'log', '--since=7.days ago', '--name-only', '--format='],
            capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=90,
        )
        files = [ln.strip() for ln in (r.stdout or '').splitlines() if ln.strip()]
        if not files:
            return None
        test_hits = sum(1 for f in files if 'test' in f.lower() or '/tests/' in f.replace('\\', '/'))
        return round(100.0 * test_hits / len(files), 1)
    except Exception:
        return None


def cmd_retro(args):
    """vision retro [--global]  -- knowledge + features + git + retro-insights.json + history."""
    global_mode = '--global' in args
    learn_dir = VISION_DIR / 'learn'
    learn_dir.mkdir(parents=True, exist_ok=True)
    hist_dir = learn_dir / 'retro-history'
    hist_dir.mkdir(parents=True, exist_ok=True)

    data = _load_json(KNOWLEDGE_FILE)
    executions = data.get('executions', [])
    last_n = executions[-10:] if len(executions) > 10 else executions
    covs = []
    for ex in last_n:
        sc = ex.get('scores') or {}
        c = sc.get('coverage')
        if c is not None:
            covs.append(float(c))

    succ = [bool(ex.get('success')) for ex in last_n if 'success' in ex]
    pass_rate = (sum(1 for s in succ if s) / len(succ)) if succ else 0.0
    if pass_rate >= 0.4:
        batting = 'Hall of Fame (.400+)'
    elif pass_rate >= 0.3:
        batting = 'Solid (.300+)'
    elif pass_rate >= 0.2:
        batting = 'Developing (.200+)'
    else:
        batting = 'Struggling (<.200)'

    # C2: Greptile batting average -- FP signal/noise trend
    # gstack: retro tracks Greptile's batting average over time
    fp_stats = data.get('fp_stats', [])
    fp_signal_verdict = ''
    fp_trend_line = ''
    if len(fp_stats) >= 4:
        half = len(fp_stats) // 2
        old_fp = sum(s.get('fp_count', 0) for s in fp_stats[:half])
        new_fp = sum(s.get('fp_count', 0) for s in fp_stats[half:])
        old_valid = sum(s.get('valid_count', 0) for s in fp_stats[:half])
        new_valid = sum(s.get('valid_count', 0) for s in fp_stats[half:])
        old_total = max(old_fp + old_valid, 1)
        new_total = max(new_fp + new_valid, 1)
        old_signal = round(old_valid / old_total * 100)
        new_signal = round(new_valid / new_total * 100)
        delta = new_signal - old_signal
        if delta > 5:
            fp_signal_verdict = f'IMPROVING (+{delta}pp) -- FP learning is working'
        elif delta < -5:
            fp_signal_verdict = f'DEGRADING ({delta}pp) -- run: vision learn prune'
        else:
            fp_signal_verdict = f'STABLE ({delta:+d}pp) -- consistent signal quality'
        fp_trend_line = f'Signal/noise: {old_signal}% -> {new_signal}% | {fp_signal_verdict}'
        # Apply confidence decay to FP patterns older than 30 days
        kd = _load_json(KNOWLEDGE_FILE)
        lp = kd.get('learned_patterns', [])
        if lp:
            kd, decay_msg = _learn_apply_decay(kd)
            KNOWLEDGE_FILE.write_text(json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8')
            fp_trend_line += f' | {decay_msg}'

    prev_snap = None
    snaps = sorted(hist_dir.glob('retro-*.json'))
    if snaps:
        try:
            prev_snap = _load_json(snaps[-1])
        except Exception:
            prev_snap = None

    wins = []
    improve = []
    habits = []
    if covs:
        wins.append(f'Latest coverage sample: {covs[-1]:.1f}%')
    if pass_rate >= 0.5:
        wins.append(f'Pipeline pass rate (last {len(succ)}): {pass_rate*100:.0f}%')
    if len(covs) >= 2 and covs[-1] < covs[0]:
        improve.append('Coverage dropped vs earlier window; review failing stages.')
    if pass_rate < 0.3:
        improve.append('Raise pass rate: investigate pipeline-report.json failures.')
    habits.append('Run vision gate before merge.')
    habits.append('Run vision retro weekly.')
    habits.append('Keep feature.spec.md GREEN before pipeline.')

    fp_list = data.get('confirmed_false_positives', [])
    fp_stats = data.get('fp_stats', [])
    cr_line = ''
    if fp_stats and len(fp_stats) >= 2:
        a, b = fp_stats[-2].get('fp_count', 0), fp_stats[-1].get('fp_count', 0)
        tr = 'down' if b < a else ('up' if b > a else 'flat')
        cr_line = f'FP trend: {tr} ({a} -> {b}) | known_fp_patterns={len(fp_list)}'

    contributors = _retro_git_contributors()
    test_ratio = _retro_test_ratio_from_git()

    print('=' * 72)
    print('VISION RETRO (gstack Reflect)')
    print('=' * 72)
    print(f'Knowledge executions (total): {len(executions)}')
    print(f'[BATTING] {batting}  pass_rate_last_10={pass_rate:.3f}')
    if len(covs) >= 2:
        delta = covs[-1] - covs[0]
        arrow = '^' if delta > 0.5 else ('v' if delta < -0.5 else '->')
        print(f'Coverage trend (last {len(covs)} samples): {arrow}  delta={delta:+.1f}%')
    elif covs:
        print(f'Coverage (last sample): {covs[-1]:.1f}%')

    # C2: Print FP signal/noise verdict
    if fp_trend_line:
        print(f'[CODE REVIEW SIGNAL] {fp_trend_line}')

    print('[WINS]')
    for w in wins[:3]:
        print(f'  - {w}')
    print('[IMPROVE]')
    for w in improve[:3]:
        print(f'  - {w}')
    print('[HABITS]')
    for w in habits[:3]:
        print(f'  - {w}')

    if cr_line:
        print('[CODE REVIEW ACCURACY]')
        print(f'  {cr_line}')

    if global_mode and FEATURES_DIR.exists():
        hotspots = {}
        for f in FEATURES_DIR.iterdir():
            if not f.is_dir():
                continue
            pr = _load_json(f / 'pipeline-report.json')
            if pr:
                dom = pr.get('domain') or pr.get('scores', {}).get('domain') or 'unknown'
                hotspots[dom] = hotspots.get(dom, 0) + 1
        if hotspots:
            print('Pipeline reports by domain (feature dirs):')
            for k, v in sorted(hotspots.items(), key=lambda x: -x[1])[:8]:
                print(f'  {k}: {v}')

    if fp_stats:
        last = fp_stats[-1]
        print(f'Last FP stats: domain={last.get("feature_type")} fp_count={last.get("fp_count")}')

    if contributors:
        print('[TEAM BREAKDOWN]')
        for c in contributors:
            print(f'  {c["name"]}: {c["commits"]} commits (7d)')
    if test_ratio is not None and test_ratio < 20:
        print(f'  [WARN] Test-related file ratio in 7d commits: {test_ratio}% (< 20%)')

    if prev_snap:
        pp = prev_snap.get('pass_rate_last_10')
        pc = prev_snap.get('coverage_last')
        print('[TREND] vs previous snapshot')
        if pp is not None:
            print(f'  pass_rate: {pp} -> {pass_rate:.3f}')
        if pc is not None and covs:
            print(f'  coverage: {pc} -> {covs[-1]:.1f}')

    git_dir = ROOT / '.git'
    if git_dir.is_dir():
        try:
            r = subprocess.run(
                ['git', '-C', str(ROOT), 'log', '--since=7.days ago', '--oneline'],
                capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60,
            )
            lines = [ln for ln in (r.stdout or '').splitlines() if ln.strip()]
            print(f'Git commits (7d): {len(lines)}')
            if lines[:5]:
                print('  Recent:')
                for ln in lines[:5]:
                    print(f'    {ln[:68]}')
        except Exception as e:
            print(f'  [WARN] git log unavailable: {e}')

    insights = {
        'timestamp': utc_now(),
        'pass_rate_last_10': round(pass_rate, 4),
        'coverage_last': covs[-1] if covs else None,
        'coverage_trend_delta': (covs[-1] - covs[0]) if len(covs) >= 2 else None,
        'batting_label': batting,
        'wins': wins[:3],
        'improve': improve[:3],
        'habits': habits[:3],
        'hotspot_files': [],
        'code_review_accuracy_note': cr_line,
        'contributors': contributors,
    }
    ri_path = learn_dir / 'retro-insights.json'
    ri_path.write_text(json.dumps(insights, indent=2, ensure_ascii=False), encoding='utf-8')
    snap_path = hist_dir / f'retro-{utc_now()[:10]}.json'
    snap_path.write_text(json.dumps(insights, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f'[retro] Wrote {ri_path}')
    print(f'[retro] Snapshot {snap_path}')
    print('=' * 72)
    _suggest_next_action(ROOT, 'retro')


# ── cmd_canary ────────────────────────────────────────────────────────────────

def cmd_canary(args):
    """vision canary <feature_dir> --url <base> [--interval 5] [--attempts 12]"""
    if not args:
        die('Usage: vision canary <feature_dir> --url <http://host:port> [--interval SEC] [--attempts N]')
    feature_dir = _resolve_feature_arg(args[0])
    if not feature_dir.is_dir():
        die(f'Not a directory: {feature_dir}')
    rest = args[1:]
    url = 'http://127.0.0.1:8000'
    interval = 5.0
    attempts = 12
    i = 0
    while i < len(rest):
        if rest[i] == '--url' and i + 1 < len(rest):
            url = rest[i + 1].rstrip('/')
            i += 2
        elif rest[i] == '--interval' and i + 1 < len(rest):
            interval = float(rest[i + 1])
            i += 2
        elif rest[i] == '--attempts' and i + 1 < len(rest):
            attempts = int(rest[i + 1])
            i += 2
        else:
            die(f'Unknown arg: {rest[i]}')

    health_url = url + '/health'
    log_path = feature_dir / '.canary-log.json'
    prev_logs = []
    if log_path.exists():
        try:
            prev_logs = json.loads(log_path.read_text(encoding='utf-8', errors='replace'))
            if not isinstance(prev_logs, list):
                prev_logs = []
        except Exception:
            prev_logs = []

    log_before_len = len(prev_logs)
    fails = 0
    for attempt in range(1, attempts + 1):
        ok = False
        try:
            req = urllib.request.Request(health_url, headers={'User-Agent': 'VisionOS-Canary/1.0'})
            with urllib.request.urlopen(req, timeout=8) as resp:
                ok = resp.status == 200
        except (urllib.error.URLError, OSError, ValueError):
            ok = False
        if not ok:
            fails += 1
        entry = {
            'ts': utc_now(),
            'url': health_url,
            'pass': bool(ok),
            'attempt': attempt,
            'failures_so_far': fails,
        }
        prev_logs.append(entry)
        status = 'PASS' if ok else 'FAIL'
        print(f'[{attempt}/{attempts}] {status} {health_url}')
        if ok:
            break
        if attempt < attempts:
            try:
                __import__('time').sleep(interval)
            except Exception:
                pass

    log_path.write_text(json.dumps(prev_logs, indent=2, ensure_ascii=False), encoding='utf-8')
    added = prev_logs[log_before_len:]
    print(f'[canary] Logged {len(prev_logs)} entries -> {log_path}')
    if log_before_len >= attempts:
        old_window = prev_logs[log_before_len - attempts : log_before_len]
        old_fails = sum(1 for e in old_window if isinstance(e, dict) and not e.get('pass'))
        new_fails = sum(1 for e in added if isinstance(e, dict) and not e.get('pass'))
        if old_fails != new_fails:
            trend = 'worse' if new_fails > old_fails else 'better'
            print(f'[canary] Failure count (prev window vs this run): {old_fails} -> {new_fails} ({trend})')
    _suggest_next_action(feature_dir, 'canary')
    sys.exit(0 if prev_logs and prev_logs[-1].get('pass') else 1)


# ── cmd_learn (6.1.87 confidence decay) ───────────────────────────────────────

def _learn_apply_decay(data: dict) -> tuple[dict, str]:
    """Decay confidence on learned_patterns when last_reinforced is stale."""
    lp = data.get('learned_patterns')
    if lp is None:
        data['learned_patterns'] = []
        lp = data['learned_patterns']
    now = datetime.now(timezone.utc)
    changed = 0
    for p in lp:
        if not isinstance(p, dict):
            continue
        conf = float(p.get('confidence', 50.0))
        ts_s = p.get('last_reinforced') or p.get('timestamp') or ''
        try:
            if 'T' in ts_s:
                last = datetime.fromisoformat(ts_s.replace('Z', '+00:00'))
                if last.tzinfo is None:
                    last = last.replace(tzinfo=timezone.utc)
                days = (now - last).total_seconds() / 86400.0
                factor = _LEARN_DECAY_PER_DAY ** max(days, 0.0)
                new_c = round(conf * factor, 3)
                if new_c != conf:
                    p['confidence'] = new_c
                    changed += 1
        except Exception:
            continue
    msg = f'decayed {changed} pattern(s); decay={_LEARN_DECAY_PER_DAY}/day since last_reinforced'
    return data, msg


def cmd_learn(args):
    """vision learn list|search|prune|export|decay"""
    if not args:
        die('Usage: vision learn <list|search|prune|export|decay> [...]')
    sub = args[0]
    KNOWLEDGE_FILE.parent.mkdir(parents=True, exist_ok=True)

    if sub == 'list':
        data = _load_json(KNOWLEDGE_FILE)
        ex = data.get('executions', [])
        fps = data.get('confirmed_false_positives', [])
        lp = data.get('learned_patterns', [])
        print(f'knowledge.json: executions={len(ex)} fp_patterns={len(fps)} learned_patterns={len(lp)}')
        for i, p in enumerate(lp[:20]):
            if not isinstance(p, dict):
                continue
            raw = float(p.get('confidence', 0))
            filled = min(10, max(0, int(raw / 10.0)))
            bar = '#' * filled + '.' * (10 - filled)
            pid = str(p.get('pattern', p.get('id', i)))[:48]
            print(f'  [{bar}] {pid}')
        return

    if sub == 'search' and len(args) > 1:
        term = args[1].lower()
        raw = KNOWLEDGE_FILE.read_text(encoding='utf-8', errors='replace') if KNOWLEDGE_FILE.exists() else ''
        hits = sum(1 for line in raw.splitlines() if term in line.lower())
        print(f'[learn] lines matching {term!r}: {hits}')
        return

    if sub == 'prune':
        keep = 200
        drop_below = None
        i = 1
        while i < len(args):
            if args[i] == '--keep' and i + 1 < len(args):
                keep = int(args[i + 1])
                i += 2
            elif args[i] == '--drop-learned-below' and i + 1 < len(args):
                drop_below = float(args[i + 1])
                i += 2
            else:
                i += 1
        data = _load_json(KNOWLEDGE_FILE)
        ex = data.get('executions', [])
        if len(ex) > keep:
            data['executions'] = ex[-keep:]
            print(f'[learn] pruned executions to last {keep}')
        else:
            print(f'[learn] executions={len(ex)} (<= keep {keep}), no execution prune')
        if drop_below is not None:
            lp = data.get('learned_patterns', [])
            new_lp = [p for p in lp if isinstance(p, dict) and float(p.get('confidence', 0)) >= drop_below]
            removed = len(lp) - len(new_lp)
            data['learned_patterns'] = new_lp
            print(f'[learn] dropped {removed} learned_pattern(s) with confidence < {drop_below}')
        KNOWLEDGE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
        return

    if sub == 'export':
        out_path = Path(args[1]) if len(args) > 1 else ROOT / '.vision' / 'learn' / 'knowledge.export.json'
        if not KNOWLEDGE_FILE.exists():
            die('No knowledge.json to export')
        out_path.write_text(KNOWLEDGE_FILE.read_text(encoding='utf-8', errors='replace'), encoding='utf-8')
        print(f'[learn] exported -> {out_path}')
        return

    if sub == 'decay':
        data = _load_json(KNOWLEDGE_FILE)
        data, msg = _learn_apply_decay(data)
        KNOWLEDGE_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
        print(f'[learn] {msg}')
        return

    die('Usage: vision learn list | search <term> | prune --keep N [--drop-learned-below 3] | export [path] | decay')


def _print_autoplan_insights(resolved: dict) -> None:
    retro = _load_json(VISION_DIR / 'learn' / 'retro-insights.json')
    if retro.get('timestamp'):
        print('[RETRO INSIGHTS]')
        print(f'  batting: {retro.get("batting_label")}  pass_rate_last_10={retro.get("pass_rate_last_10")}')
    if resolved.get('taste_decisions'):
        print('[TASTE DECISIONS]')
        for t in resolved['taste_decisions']:
            print(f'  - {t}')


# ── cmd_autoplan (CEO -> Design + Eng) ───────────────────────────────────────

def cmd_autoplan(args):
    """vision autoplan <feature_dir>  -- orch.evaluate_quality + design.plan-review + dev.eng-review
    C3: Reads yc-reframe.json to inject office-hours context into CEO/Design/Eng reviews.
    Completes the full Think->Plan chain.
    """
    if not args:
        die('Usage: vision autoplan <feature_dir>')
    feature_dir = _resolve_feature_arg(args[0])
    if not feature_dir.is_dir():
        die(f'Not a directory: {feature_dir}')
    if not (feature_dir / 'feature.spec.md').exists():
        die(f'feature.spec.md missing in {feature_dir}')

    # C3: Load yc-reframe.json context from office-hours
    yc_file = feature_dir / 'yc-reframe.json'
    if yc_file.exists():
        try:
            yc = json.loads(yc_file.read_text(encoding='utf-8', errors='replace'))
            print(f'[OFFICE-HOURS] Context loaded from yc-reframe.json')
            print(f'  Title: {yc.get("title", "?")} | Mode: {yc.get("mode", "?")} | Recommended: Approach {yc.get("recommended_approach", "A")}')
            if yc.get('scope_signal'):
                print(f'  [WARN] Scope signal detected -- consider narrowing before planning')
        except Exception:
            pass

    steps = [
        ('orch.evaluate_quality', 'generate.py', []),
        ('design.plan-review', 'run.py', []),
        ('dev.eng-review', 'run.py', []),
    ]
    step_results = []
    for skill_name, script_name, extra in steps:
        rc = _run_skill_argv(skill_name, script_name, [str(feature_dir)] + extra)
        step_results.append({'skill': skill_name, 'script': script_name, 'returncode': rc})
        if rc != 0:
            print(f'[autoplan] STOP: {skill_name} exited {rc}')
            resolved = _auto_resolve_decision(feature_dir)
            _print_autoplan_insights(resolved)
            _save_autoplan_decision(feature_dir, resolved, step_results)
            _suggest_next_action(feature_dir, 'autoplan')
            sys.exit(rc)

    resolved = _auto_resolve_decision(feature_dir)
    _print_autoplan_insights(resolved)
    _save_autoplan_decision(feature_dir, resolved, step_results)
    print('[autoplan] CEO + Design + Eng reviews completed OK')
    _suggest_next_action(feature_dir, 'autoplan')
    sys.exit(0)


def cmd_ship(args):
    """vision ship <feature_dir>  -> ops.ship"""
    if not args:
        die('Usage: vision ship <feature_dir>')
    feature_dir = _resolve_feature_arg(args[0])
    rc = _run_skill_argv('ops.ship', 'run.py', [str(feature_dir)])
    _suggest_next_action(feature_dir, 'ship')
    sys.exit(rc)


def cmd_investigate(args):
    """vision investigate <feature_dir>  -> orch.investigate"""
    if not args:
        die('Usage: vision investigate <feature_dir>')
    feature_dir = _resolve_feature_arg(args[0])
    rc = _run_skill_argv('orch.investigate', 'run.py', [str(feature_dir)])
    if rc == 0:
        _suggest_next_action(feature_dir, 'gate')
    sys.exit(rc)


def cmd_benchmark(args):
    """vision benchmark <feature_dir>  -> test.benchmark"""
    if not args:
        die('Usage: vision benchmark <feature_dir>')
    feature_dir = _resolve_feature_arg(args[0])
    sys.exit(_run_skill_argv('test.benchmark', 'run.py', [str(feature_dir)]))


def cmd_guard(args):
    """vision guard <feature_dir> <check|freeze|unfreeze|status> [...]"""
    if len(args) < 2:
        die('Usage: vision guard <feature_dir> <check|freeze|unfreeze|status> [args...]')
    feature_dir = _resolve_feature_arg(args[0])
    rc = subprocess.run(
        [sys.executable, str(_skill_script('ops.guard'))] + [str(feature_dir)] + args[1:],
        cwd=str(ROOT),
    ).returncode
    sys.exit(rc)


def cmd_design_consult(args):
    """vision design-consult <feature_dir>  -> design.consultation"""
    if not args:
        die('Usage: vision design-consult <feature_dir>')
    feature_dir = _resolve_feature_arg(args[0])
    sys.exit(_run_skill_argv('design.consultation', 'run.py', [str(feature_dir)]))


def cmd_design_doc(args):
    """vision design-doc <feature_dir>
    B3: Propagate DESIGN.md to all downstream skills.
    Runs design.html to generate DesignSystem.jsx/css from DESIGN.md.
    Completes the office-hours -> design-doc -> autoplan -> auto chain.
    """
    if not args:
        die('Usage: vision design-doc <feature_dir>')
    feature_dir = _resolve_feature_arg(args[0])
    if not feature_dir.exists():
        die(f'Feature dir not found: {feature_dir}')

    print('=' * 60)
    print('VISION OS DESIGN-DOC -- Design System Propagation')
    print(f'Feature: {feature_dir.name}')
    print('=' * 60)

    # Step 1: Check sources
    design_md = feature_dir / 'DESIGN.md'
    consultation_report = feature_dir / 'design-consultation-report.json'
    tokens_css = feature_dir / 'design.tokens.css'

    print(f'  DESIGN.md:                  {"found" if design_md.exists() else "missing -- run vision design-consult first"}')
    print(f'  design-consultation-report: {"found" if consultation_report.exists() else "missing"}')
    print(f'  design.tokens.css:          {"found" if tokens_css.exists() else "missing"}')

    if not design_md.exists() and not consultation_report.exists():
        print('\n  [WARN] No design sources found.')
        print('  Run: vision design-consult <feature_dir>  to generate DESIGN.md first')
        sys.exit(1)

    # Step 2: Run design.html to generate DesignSystem.jsx/css
    print('\n[1/2] Generating DesignSystem.jsx + DesignSystem.css...')
    rc = _run_skill_argv('design.html', 'run.py', [str(feature_dir)])
    if rc != 0:
        print('  [WARN] design.html had issues -- check design-html-report.json')

    # Step 3: Run design.tokens if not already done
    tokens_skill = SKILLS_DIR / 'design.tokens' / 'scripts' / 'generate.py'
    if tokens_skill.exists() and not tokens_css.exists():
        print('[2/2] Generating design.tokens.css...')
        subprocess.run(
            [sys.executable, str(tokens_skill), str(feature_dir)],
            cwd=str(ROOT), capture_output=True, encoding='utf-8', errors='replace'
        )
    else:
        print('[2/2] design.tokens.css already present -- skipping')

    # Summary
    ds_jsx = feature_dir / 'code' / 'frontend' / 'src' / 'DesignSystem.jsx'
    ds_css = feature_dir / 'code' / 'frontend' / 'src' / 'DesignSystem.css'
    print('\n[DESIGN-DOC] Artifacts:')
    for p in [design_md, consultation_report, tokens_css, ds_jsx, ds_css]:
        rel = p.relative_to(ROOT) if p.is_absolute() else p
        print(f'  {"[OK]" if p.exists() else "[--]"} {rel}')

    print('\nNext: vision auto <feature_dir>  (code.frontend will consume DESIGN.md automatically)')
    print('=' * 60)
    _suggest_next_action(feature_dir, 'auto')


def cmd_sprint(args):
    """vision sprint "<자연어 설명>"

    자연어 입력 하나로 전체 21단계 파이프라인 자동 실행.
    CLI 옵션 없이 자연어만으로 동작.

    예시:
      vision sprint "결제 시스템 만들어줘. Stripe 연동, 정기결제"
      vision sprint "소셜 미디어 피드 기능"
      vision sprint "재고 관리 시스템"

    자동 처리:
      - 제품명/슬러그 자동 추출
      - FEAT ID 자동 생성
      - 도메인 자동 감지
      - 전체 21단계 파이프라인 실행
      - 5개 개입 포인트에서만 확인 (taste memory 있으면 자동 스킵)

    Role/Skill 학습:
      - 실행 결과 → knowledge.json 자동 업데이트
      - Role 성능 지표 자동 추적
      - 다음 sprint에 자동 반영
    """
    if not args:
        die('Usage: vision sprint "<자연어 설명>"\n예시: vision sprint "결제 시스템 만들어줘"')

    # ── 자연어에서 정보 추출 ──────────────────────────────────────────────────
    import re as _re
    import time as _time

    # ── 입력 처리: 파일(.md/.txt) / 자연어 문자열 ──────────────────────────────
    first_arg = args[0] if args else ''
    sprint_file_path = None

    if first_arg and (first_arg.endswith('.md') or first_arg.endswith('.txt')):
        # 파일 입력 모드 — 탐색 순서:
        # 1. 절대 경로
        # 2. sprints/ 폴더 (권장 위치)
        # 3. 프로젝트 루트
        # 4. features/ 폴더
        sprint_file = Path(first_arg)
        if not sprint_file.is_absolute():
            candidates = [
                ROOT / 'sprints' / first_arg,   # 권장: sprints/payment-system.md
                ROOT / first_arg,               # 루트: payment-system.md
                ROOT / 'features' / first_arg,  # features/ 하위
            ]
            sprint_file = next((c for c in candidates if c.exists()), ROOT / 'sprints' / first_arg)
        if not sprint_file.exists():
            die(f'파일을 찾을 수 없습니다: {first_arg}\n'
                f'\n  권장 위치: sprints/{first_arg}\n'
                f'  파일 생성: vision sprint-init {first_arg.replace(".md","").replace(".txt","")}')
        natural_input = sprint_file.read_text(encoding='utf-8', errors='replace').strip()
        sprint_file_path = sprint_file
        print(f'[SPRINT] 파일 로드: {sprint_file.name} ({len(natural_input)}자)')
    else:
        # 자연어 직접 입력
        natural_input = ' '.join(args)

    print('=' * 70)
    print('VISION OS SPRINT')
    print(f'입력: "{natural_input}"')
    print('=' * 70)

    # 도메인 자동 감지
    domain_keywords = {
        'payment':       ['결제', '페이', 'stripe', 'billing', '구독', '정기결제', 'payment'],
        'ecommerce':     ['쇼핑', '상품', '장바구니', '주문', 'shop', 'cart', 'ecommerce'],
        'social_media':  ['소셜', '피드', '팔로우', '게시물', 'social', 'feed', 'post'],
        'gaming':        ['게임', '플레이어', '점수', '랭킹', 'game', 'player', 'score'],
        'video_streaming':['영상', '스트리밍', '동영상', 'video', 'stream', 'youtube'],
        'supply_chain':  ['재고', '물류', '공급망', 'inventory', 'supply', 'logistics'],
        'smart_city':    ['도시', '교통', '센서', 'city', 'traffic', 'sensor'],
        'iot':           ['IoT', '디바이스', '센서', 'device', 'iot', 'mqtt'],
    }
    detected_domain = 'general'
    nl_lower = natural_input.lower()
    for domain, keywords in domain_keywords.items():
        if any(kw.lower() in nl_lower for kw in keywords):
            detected_domain = domain
            break

    # 슬러그 자동 생성 (자연어 → kebab-case)
    slug_words = _re.sub(r'[^\w\s가-힣]', '', natural_input).split()[:4]
    slug_map = {
        '결제': 'payment', '시스템': 'system', '만들어줘': '',
        '소셜': 'social', '미디어': 'media', '피드': 'feed',
        '게임': 'gaming', '쇼핑': 'shop', '재고': 'inventory',
        '관리': 'management', '플랫폼': 'platform', '서비스': 'service',
        '기능': 'feature', '앱': 'app', '대시보드': 'dashboard',
    }
    slug_parts = []
    for w in slug_words:
        mapped = slug_map.get(w, w.lower() if w.isascii() else '')
        if mapped:
            slug_parts.append(mapped)
    slug = '-'.join(slug_parts[:3]) if slug_parts else 'feature'
    slug = _re.sub(r'-+', '-', slug).strip('-') or 'feature'

    # FEAT ID 자동 생성 (타임스탬프 기반)
    feat_id = f'FEAT-{int(_time.time()) % 10000:04d}'

    print(f'\n[SPRINT] 자동 감지:')
    print(f'  도메인: {detected_domain}')
    print(f'  슬러그: {slug}')
    print(f'  FEAT ID: {feat_id}')
    print(f'  Feature 경로: features/{feat_id}-{slug}/')

    # ── 개입 포인트 1: THINK 확인 ─────────────────────────────────────────────
    # taste memory 확인 (이전 선택 있으면 자동 스킵)
    knowledge_file = VISION_DIR / 'learn' / 'knowledge.json'
    kd = _load_json(knowledge_file)
    past_decisions = kd.get('autoplan_decisions', {})
    has_taste_memory = bool(past_decisions)

    print(f'\n[SPRINT] Taste memory: {"있음 (자동 적용)" if has_taste_memory else "없음 (첫 실행)"}')
    print(f'[SPRINT] 전체 21단계 파이프라인을 자동 실행합니다.')
    print(f'[SPRINT] 개입 포인트: 최대 2곳 (CRITICAL 버그 발견 시, BLOCKED 판정 시)')
    print()

    # ── Step 1: THINK — new-feature (자동) ───────────────────────────────────
    print('[1/7] THINK: 제품 방향 검토 + PRD 생성...')
    feat_dir = FEATURES_DIR / f'{feat_id}-{slug}'
    if feat_dir.exists():
        print(f'  [SKIP] {feat_dir.name} 이미 존재')
    else:
        rc = subprocess.run(
            [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
             'new-feature', feat_id, slug, '--desc', natural_input],
            cwd=str(ROOT)
        ).returncode
        if rc != 0:
            die('[SPRINT] THINK 단계 실패 — PRD 생성 오류')

    # ── Step 2: PLAN — autoplan (자동) ───────────────────────────────────────
    print('\n[2/7] PLAN: CEO + 아키텍처 + 디자인 리뷰 (자동)...')
    rc = subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
         'autoplan', str(feat_dir)],
        cwd=str(ROOT)
    ).returncode
    if rc != 0:
        print('  [WARN] PLAN 단계 경고 — 계속 진행')

    # ── Step 3: DESIGN — design-consult (taste memory 있으면 자동) ───────────
    print('\n[3/7] DESIGN: 디자인 시스템 생성...')
    if has_taste_memory:
        print('  [AUTO] Taste memory 적용 — 이전 선택 자동 사용')
    rc = subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
         'design-consult', str(feat_dir)],
        cwd=str(ROOT)
    ).returncode
    if rc != 0:
        print('  [WARN] DESIGN 단계 경고 — 계속 진행')

    # design-doc: DESIGN.md → DesignSystem.jsx 자동 생성
    subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
         'design-doc', str(feat_dir)],
        cwd=str(ROOT), capture_output=True
    )

    # ── Step 4: BUILD — auto (21단계 파이프라인 자동) ─────────────────────────
    print('\n[4/7] BUILD: 21단계 파이프라인 자동 실행...')
    print('  [REVIEW] CEO+Eng+Design 리뷰')
    print('  [PRD] → [MODULES] → [FEATURES] → [TASKS]')
    print('  [DESIGN] → [COMPONENTS] → [I18N] → [DESIGN→CODE]')
    print('  [CODE] → [TEST] → [SECURITY] → [PERFORMANCE]')
    print('  [DATABASE] → [API DOCS] → [MONITORING]')
    print('  [LOCAL TEST] → [DESIGN QA] → [BROWSER] → [CI/CD] → [LEARN]')
    rc = subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
         'auto', str(feat_dir)],
        cwd=str(ROOT)
    ).returncode

    # ── Step 5: REVIEW — ship (CRITICAL 버그 있으면 개입 포인트) ─────────────
    print('\n[5/7] REVIEW: 코드 리뷰 + QA + 문서 동기화...')
    ship_result = subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
         'ship', str(feat_dir)],
        cwd=str(ROOT), capture_output=True, text=True,
        encoding='utf-8', errors='replace'
    )
    ship_report = _load_json(feat_dir / 'ship-report.json')
    verdict = ship_report.get('verdict', '')

    if 'BLOCKED' in verdict:
        # 개입 포인트 2: BLOCKED 판정
        print(f'\n  [SPRINT] BLOCKED 판정 — 확인 필요')
        blockers = ship_report.get('blockers', [])
        for b in blockers:
            print(f'  [BLOCKED] {b}')
        print(f'\n  수정 후 다시 실행: vision sprint "{natural_input}"')
        print(f'  또는 강제 진행: vision land-deploy {feat_dir.relative_to(ROOT)}')
        _update_role_learning(feat_dir, 'sprint_blocked', kd, knowledge_file)
        sys.exit(1)
    else:
        print(f'  [PASS] Ship 판정: {verdict}')

    # ── Step 6: SHIP — land-deploy + canary (자동) ───────────────────────────
    print('\n[6/7] SHIP: 배포 + 카나리 모니터링...')
    subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'),
         'land-deploy', str(feat_dir), '--dry-run'],
        cwd=str(ROOT)
    )

    # ── Step 7: LEARN — retro + 학습 업데이트 (자동) ─────────────────────────
    print('\n[7/7] LEARN: 패턴 학습 + Role/Skill 성능 업데이트...')
    _update_role_learning(feat_dir, 'sprint_complete', kd, knowledge_file)
    subprocess.run(
        [sys.executable, str(VISION_DIR / 'bin' / 'vision.py'), 'retro'],
        cwd=str(ROOT), capture_output=True
    )

    # ── 완료 ─────────────────────────────────────────────────────────────────
    pipe_report = _load_json(feat_dir / 'pipeline-report.json')
    scores = pipe_report.get('scores', {})
    print('\n' + '=' * 70)
    print('SPRINT COMPLETE')
    print(f'  Feature:  {feat_dir.name}')
    print(f'  Domain:   {detected_domain}')
    print(f'  PRD:      {scores.get("prd", "?")}/100')
    print(f'  Security: {scores.get("security", "?")}/100')
    print(f'  Coverage: {scores.get("coverage", "?")}%')
    print(f'  Gate:     {"PASS" if pipe_report.get("pipeline_success") else "FAIL"}')
    print(f'\n  다음: vision sprint "다음 기능 설명"')
    print('=' * 70)


def _update_role_learning(feature_dir: Path, event: str, kd: dict, knowledge_file: Path) -> None:
    """Role/Skill 학습 데이터 업데이트.
    실행 결과를 knowledge.json에 저장하여 다음 sprint에 자동 반영.
    """
    pipe = _load_json(feature_dir / 'pipeline-report.json')
    scores = pipe.get('scores', {})
    ctx = _load_json(feature_dir / 'context.analysis.json')
    domain = ctx.get('domain', 'general')

    # Role 성능 지표 업데이트
    role_metrics = kd.setdefault('role_metrics', {})

    # CEO 성능
    prd_score = scores.get('prd', 0)
    if prd_score:
        ceo = role_metrics.setdefault('ceo', {'prd_scores': [], 'avg_prd': 0})
        ceo['prd_scores'] = ceo['prd_scores'][-19:] + [prd_score]
        ceo['avg_prd'] = round(sum(ceo['prd_scores']) / len(ceo['prd_scores']), 1)

    # Deployer 성능
    deploy_ok = pipe.get('verified', False) or pipe.get('pipeline_success', False)
    dep = role_metrics.setdefault('deployer', {'deploys': 0, 'success': 0, 'success_rate': 0})
    dep['deploys'] += 1
    if deploy_ok:
        dep['success'] += 1
    dep['success_rate'] = round(dep['success'] / max(dep['deploys'], 1) * 100, 1)

    # Designer 성능
    design_score = scores.get('design', 0)
    if design_score:
        dm = role_metrics.setdefault('designer', {'scores': [], 'avg': 0})
        dm['scores'] = dm['scores'][-19:] + [design_score]
        dm['avg'] = round(sum(dm['scores']) / len(dm['scores']), 1)

    # Developer 성능
    code_score = scores.get('prd', 0)
    coverage = scores.get('coverage', 0)
    if coverage:
        dev = role_metrics.setdefault('developer', {'coverage': [], 'avg_coverage': 0})
        dev['coverage'] = dev['coverage'][-19:] + [coverage]
        dev['avg_coverage'] = round(sum(dev['coverage']) / len(dev['coverage']), 1)

    # Tester 성능
    if coverage:
        tst = role_metrics.setdefault('tester', {'coverage': [], 'avg_coverage': 0})
        tst['coverage'] = tst['coverage'][-19:] + [coverage]
        tst['avg_coverage'] = round(sum(tst['coverage']) / len(tst['coverage']), 1)

    # Securer 성능
    sec_score = scores.get('security', 0)
    if sec_score:
        sec = role_metrics.setdefault('securer', {'scores': [], 'avg': 0})
        sec['scores'] = sec['scores'][-19:] + [sec_score]
        sec['avg'] = round(sum(sec['scores']) / len(sec['scores']), 1)

    # Sprint 이벤트 기록
    sprint_log = kd.setdefault('sprint_log', [])
    sprint_log.append({
        'timestamp': utc_now(),
        'feature': feature_dir.name,
        'domain': domain,
        'event': event,
        'scores': scores,
    })
    kd['sprint_log'] = sprint_log[-50:]  # 최근 50개 유지

    knowledge_file.parent.mkdir(parents=True, exist_ok=True)
    knowledge_file.write_text(
        json.dumps(kd, indent=2, ensure_ascii=False), encoding='utf-8'
    )
    print(f'  [LEARN] Role 성능 지표 업데이트 완료')
    if role_metrics.get('developer', {}).get('avg_coverage', 0):
        print(f'  [LEARN] Developer 평균 커버리지: {role_metrics["developer"]["avg_coverage"]}%')
    if role_metrics.get('securer', {}).get('avg', 0):
        print(f'  [LEARN] Securer 평균 보안 점수: {role_metrics["securer"]["avg"]}/100')


def cmd_sprint_init(args):
    """vision sprint-init <project-name>
    스프린트 요구사항 파일 템플릿 생성.
    생성된 파일을 편집 후 vision sprint <file>.md 로 실행.

    예시:
      vision sprint-init payment-system   → payment-system.md 생성
      vision sprint-init social-feed      → social-feed.md 생성
      vision sprint-init inventory-mgmt   → inventory-mgmt.md 생성
    """
    if not args:
        die('Usage: vision sprint-init <project-name>\n예시: vision sprint-init payment-system')

    project_name = args[0].lower().replace(' ', '-').replace('_', '-')
    if not project_name.endswith('.md'):
        project_name += '.md'

    output_path = ROOT / 'sprints' / project_name
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if output_path.exists():
        print(f'[WARN] 파일이 이미 존재합니다: {output_path}')
        print(f'  편집 후 실행: vision sprint {project_name}')
        sys.exit(0)

    slug = project_name.replace('.md', '')
    title = slug.replace('-', ' ').title()

    template = f'''# {title}

## 설명
{title} 서비스. (여기에 서비스 설명을 작성하세요)

## 핵심 기능
- 기능 1 (예: 사용자 인증/인가)
- 기능 2 (예: 핵심 비즈니스 로직)
- 기능 3 (예: 데이터 관리)
- 기능 4 (예: 알림/모니터링)

## 기술 스택
- Backend: FastAPI (Python)
- Database: PostgreSQL
- Cache: Redis
- Deploy: Docker

## 성공 기준
- API 응답시간 < 200ms
- 테스트 커버리지 >= 95%
- 보안 점수 100/100
- 가용성 99.9%

## 도메인
(선택: payment / ecommerce / social_media / gaming / video_streaming / supply_chain / smart_city / iot / general)
general

## 참고사항
(추가 요구사항, 제약사항, 참고 링크 등)
'''

    output_path.write_text(template, encoding='utf-8')
    print(f'[OK] 요구사항 파일 생성: {output_path.name}')
    print(f'')
    print(f'  1. 파일 편집: {output_path.name}')
    print(f'  2. 스프린트 실행: vision sprint {output_path.name}')
    print(f'')
    print(f'  파일 위치: {output_path}')


def cmd_land_deploy(args):
    """vision land-deploy <feature_dir> [--dry-run]
    6.1.78: gstack /land-and-deploy -- Merge -> CI -> Deploy -> Health -> Canary.
    """
    if not args:
        die('Usage: vision land-deploy <feature_dir> [--dry-run]')
    feature_dir = _resolve_feature_arg(args[0])
    dry_run = '--dry-run' in args
    rc = _run_skill_argv('ops.land-deploy', 'run.py', [str(feature_dir)] + (['--dry-run'] if dry_run else []))
    sys.exit(rc)


def cmd_multi(args):
    """vision multi <feature_dir> [...]  -- parallel pipeline (max 4 workers)."""
    if not args:
        die('Usage: vision multi <feature_dir> [feature_dir ...]')
    dirs = [_resolve_feature_arg(a) for a in args]
    for d in dirs:
        if not d.is_dir() or not (d / 'feature.spec.md').exists():
            die(f'Invalid feature dir or missing feature.spec.md: {d}')
    pipeline = SCRIPTS_DIR / 'pipeline.py'
    if not pipeline.exists():
        die(f'pipeline.py not found: {pipeline}')

    workers = min(4, len(dirs))

    def _one(fd: Path) -> tuple[str, int]:
        r = subprocess.run(
            [sys.executable, str(pipeline), str(fd)],
            cwd=str(ROOT),
        )
        return (str(fd), r.returncode)

    print(f'[multi] Running {len(dirs)} pipeline(s), workers={workers}')
    codes = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = [pool.submit(_one, d) for d in dirs]
        for fu in as_completed(futs):
            path_s, code = fu.result()
            codes.append(code)
            print(f'[multi] done rc={code} {path_s}')
    bad = sum(1 for c in codes if c != 0)
    _suggest_next_action(dirs[0], 'multi')
    sys.exit(1 if bad else 0)


def _print_usage() -> None:
    exe = sys.executable
    print('Vision OS CLI (gstack Sprint)')
    print(f'Usage: {exe} .vision/bin/vision.py <command> [args]')
    print('')
    print('Core:')
    print('  sprint <file.md>              - 파일에서 요구사항 읽어 전체 21단계 자동 실행 (권장)')
    print('  sprint "<자연어>"              - 자연어 입력으로 전체 21단계 자동 실행')
    print('  sprint-init <project-name>    - 요구사항 파일 템플릿 생성 (payment-system.md 등)')
    print('  new-feature <FEAT-ID> <slug> [--desc "..."] [--mode startup|builder]')
    print('  auto <feature_dir>            - normalize then full pipeline')
    print('  normalize <feature_dir>')
    print('  run-pipeline <feature_dir>')
    print('  gate [feature_dir]            - quality gate')
    print('  status                        - Review Readiness dashboard')
    print('Reflect / ops:')
    print('  retro [--global]              - knowledge + optional git 7d summary')
    print('  canary <feature_dir> --url U [--interval SEC] [--attempts N]')
    print('  learn <list|search|prune|export|decay> ...')
    print('  ship <feature_dir>            - ops.ship readiness')
    print('  investigate <feature_dir>     - orch.investigate')
    print('  benchmark <feature_dir>       - test.benchmark')
    print('  guard <feature_dir> <check|freeze|unfreeze|status> ...')
    print('  design-consult <feature_dir>  - design.consultation')
    print('Planning:')
    print('  autoplan <feature_dir>        - CEO + design plan + eng review (writes autoplan-decision.json)')
    print('  land-deploy <feature_dir> [--dry-run] - Merge->CI->Deploy->Health->Canary')
    print('  design-doc <feature_dir>              - Propagate DESIGN.md to all downstream skills')
    print('  multi <dir> [dir ...]         - parallel pipelines (max 4 workers)')
    print('  help | -h | --help')


def main() -> None:
    argv = sys.argv[1:]
    if not argv or argv[0] in ('-h', '--help', 'help'):
        _print_usage()
        sys.exit(0 if argv else 1)

    cmd, *rest = argv
    dispatch = {
        'new-feature': cmd_new_feature,
        'auto': cmd_auto,
        'normalize': cmd_normalize,
        'gate': cmd_gate,
        'run-pipeline': cmd_run_pipeline,
        'status': cmd_status,
        'retro': cmd_retro,
        'canary': cmd_canary,
        'learn': cmd_learn,
        'autoplan': cmd_autoplan,
        'ship': cmd_ship,
        'investigate': cmd_investigate,
        'benchmark': cmd_benchmark,
        'guard': cmd_guard,
        'design-consult': cmd_design_consult,
        'design_consult': cmd_design_consult,
        'multi': cmd_multi,
        'land-deploy': cmd_land_deploy,
        'design-doc':    cmd_design_doc,
        'sprint':         cmd_sprint,
        'sprint-init':    cmd_sprint_init,
    }
    fn = dispatch.get(cmd)
    if not fn:
        die(f'Unknown command: {cmd}. Run: {sys.executable} .vision/bin/vision.py help')
    fn(rest)


if __name__ == '__main__':
    main()
