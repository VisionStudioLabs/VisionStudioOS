# Vision OS — Master Architecture Document

**Version:** v5.9  
**Status:** World-Class Pipeline Complete — 실제 서비스 개발 단계 진입  
**Last Updated:** 2026-06-30

---

## 1. Core Principles

### 1.1 Recommendation ≠ Execution
AI/에이전트/자동화는 **항상 제안(proposal)**만 한다.  
**실행(execution)**은 반드시 계약(contracts) 준수 + 승인(approval) + 게이트(gate) 통과를 만족해야 한다.

### 1.2 The OS Must Outlive Tools
특정 도구/모델/IDE 이름은 아키텍처에서 제거한다.  
실행 주체는 **Execution Backend Registry**로 추상화한다.

### 1.3 Contracts Are Immutable Anchors
계약(contract)은 v1.0에서 변경 불가를 원칙으로 한다.  
자동화/스킬/역할 구현은 진화할 수 있지만, 계약은 헌법이다.

### 1.4 Gate Is the Final Judge
Gate는 "체크 도구"가 아니라 **최종 판사**다.  
Gate 실패 = 실행 불가. 우회 금지.

### 1.5 Build Real, Evolve Together
실제 서비스를 Vision OS로 개발하면서 시스템을 고도화한다.  
테스트 도메인 검증 → 실제 서비스 개발 → Vision OS 재개선 (선순환)

---

## 2. Repository Structure

```
VisionStudioOS/
├── docs/
│   ├── contracts/               # Immutable rules (6개)
│   ├── releases/                # release-v1.0.md
│   ├── architecture.md          # 시스템 아키텍처 (이 파일)
│   ├── roadmap.md               # 프로젝트 로드맵
│   ├── design-system.md         # 디자인 시스템
│   ├── roles.md                 # 역할 정의
│   ├── error-codes.md           # 에러 코드
│   ├── ide-integration.md       # IDE 통합 가이드
│   ├── plugin-system.md         # 플러그인 시스템
│   └── ai-model-strategy.md     # AI 모델 전략
├── features/                    # Feature implementations (실제 서비스 단위)
│   └── FEAT-<ID>-<slug>/        # feature 단위 (spec, tasks, code, tests 등)
├── skills/                      # 22개 완성 skill (32개 디렉토리)
│   ├── prd.normalize/  prd.generate/  tasks.generate/
│   ├── design.tokens/  design.generator/  design.curation/  design.map/
│   ├── design.i18n/  design.trend-learning/  design.validator/
│   ├── dev.scaffold/  dev.scaffold.advanced/  dev.checklist/
│   ├── code.backend/  code.frontend/  code.database/  code.deployment/
│   ├── test.plan/  test.unit/  test.integration/  test.frontend/  test.performance/
│   ├── ops.build/  ops.health/  security.scan/  fixups.generate/
│   └── orch.evaluate_quality/  orch.decide_next/  orch.check_schedule/
│       orch.collect_status/  orch.record_decision/  orch.trigger_roles/
├── .vision/
│   ├── scripts/
│   │   ├── analyzers/           # code-analyzer.py, design-analyzer.py, prd-analyzer.py, security-analyzer.py
│   │   ├── pipeline.py          # 15-stage pipeline
│   │   ├── design-loop.py       # 디자인 5차원 루프
│   │   ├── gate.py              # Gate engine
│   │   ├── vision-gate.sh       # Gate 실행 shell
│   │   ├── autofix.py           # 자동 수정
│   │   ├── context-analyzer.py
│   │   ├── mechanisms.py
│   │   ├── plugin_system.py
│   │   ├── benchmark.py
│   │   └── test-local.py
│   ├── config/
│   │   ├── process-flow.yaml
│   │   ├── hybrid.yaml
│   │   ├── design-benchmarks.json   # 도메인별 디자인 벤치마크
│   │   └── domains-50-ultimate.json # 50개 도메인 정의
│   ├── data/
│   │   ├── curation-index.json      # 단일 진실 원천
│   │   ├── oss-patterns.json        # 185개 실측 패턴
│   │   └── dribbble-trends.json     # 29개 트렌드 태그
│   ├── core/                    # (reserved for future runtime modules)
│   ├── orchestrator/            # unified-orchestrator-v2.py
│   ├── plugins/
│   │   ├── code-quality/        # mypy.plugin.yaml, pylint.plugin.yaml
│   │   ├── design/              # lighthouse.plugin.yaml
│   │   └── security/            # bandit.plugin.yaml, safety.plugin.yaml
│   ├── learn/
│   │   ├── knowledge.json
│   │   └── design-knowledge.json
│   ├── context/
│   │   ├── architecture.md  boundaries.md  decisions.md
│   │   ├── glossary.md  project.md
│   │   └── relevance-scorer.py
│   ├── bin/                     # vision (CLI), vision.py
│   ├── execution/               # backends.yaml, policy.yaml
│   ├── templates/               # feature.spec.md
│   ├── agents/
│   │   ├── roles/               # 10개 role yaml (approver/designer/developer/documenter/operator/orchestrator/pipeline.pdd/planner/securer/tester)
│   │   └── skills/              # 9개 skill stub yaml (orch.*/prd.normalize/tasks.generate/fixups.generate)
│   ├── schemas/                 # gate.report.schema.json
│   ├── runbooks/                # dev.md
│   ├── checks/                  # checklist.shipped.md, template.shipped.md
│   ├── hooks/                   # install.sh, pre-push
│   ├── rules/                   # quality.md
│   ├── cache/                   # design-ultimate/, loop-system/
│   ├── tests/                   # prd-normalize/ (15개 테스트 케이스)
│   ├── runs/                    # 실행 증거 (retention policy 적용)
│   └── vision.config.yaml
├── extensions/vscode-vision/    # VSCode Extension v0.1.0
│   └── src/                     # extension.ts, dashboard.ts, visionRunner.ts, lspClient.ts 등
├── deployment/
│   ├── monitoring/              # dashboard-config.yaml
│   └── production/              # config.yaml, deploy.ps1, security-hardening.yaml
├── examples/case-studies/       # Case studies
├── .github/workflows/           # ci-cd.yml, production-deploy.yml, vision-gate.yml
├── .amazonq/rules/              # ai-rules.md, memory-bank/
├── readme.md                    # 프로젝트 개요
├── .ai-rules.md                 # AI 규칙 (모든 IDE)
├── requirements.txt             # FastAPI/SQLAlchemy/Pydantic 등 프로덕션 의존성
├── requirements-tools.txt       # pylint/mypy/bandit/black 등 개발 도구
├── .cursorrules                 # Cursor IDE 규칙
├── .editorconfig                # 에디터 설정
└── .gitignore / .gitattributes  # Git 설정
```

### Source of Truth
- **Master architecture:** `docs/architecture.md`
- **Immutable rules:** `docs/contracts/*.md`
- **Feature truth:** `features/<FEAT-ID>/*`
- **Skill truth:** `skills/<skill-name>/`
- **Runtime:** `.vision/*`

---

## 3. Immutable Contracts (v1.0)

```
docs/contracts/
├── execution.contract.md           # 실행 경로와 안전 경계
├── gate.contract.md                # 품질 강제 최종 판사
├── role.contract.md                # 9개 역할 책임과 경계
├── skill.package.spec.md           # 스킬 패키지 표준
├── decision.contract.md            # 의사결정 포맷
├── artifact.retention.contract.md  # 아티팩트 보관 정책
└── ai-role.enforcement.md          # AI 역할 강제 규칙
```

---

## 4. Role System (9개 고정)

| Role | Primary Output | Hard Rule |
|------|----------------|-----------|
| Orchestrator | feature.status.md, feature.next.md | 제안만, 실행 금지 |
| Planner | feature.spec.md, feature.tasks.md | 구현 가능성 기준으로 압축 |
| Designer | design.tokens.md, design.map.md | 토큰/맵의 일관성 |
| Developer | code/ + dev.scaffold.md | 변경은 diff/audit 가능해야 함 |
| Tester | test.plan.md + tests/ | 검증 가능성 고정 |
| Securer | security.review.md | 위험 차단 권한 보유 |
| Operator | ops.plan.md, runbook.md | 배포/롤백/관측 고정 |
| Approver | feature.approval.md | 서명 없으면 실행 불가 |
| Documenter | docs 업데이트 + decisions log | "why"를 남김 |

---

## 5. Skill System (22개 완성 / 32개 디렉토리)

### 5.1 Skill Package Standard
```
skills/<skill>/
├── SKILL.md              # 스킬 존재 이유와 사용법
├── policy.yaml           # 위험도/권한/실행 제약
├── scripts/              # 실행 스크립트
└── tests/                # 최소 1개
```

### 5.2 Skills (22개 완성 / 32개 디렉토리)

> 일부 skill (design.generator, design.i18n, design.validator, orch.record_decision, orch.trigger_roles)은 scripts/tests 존재하나 policy.yaml 미완성 상태

**PRD & Planning (2개)**
- `prd.normalize` — PRD 정규화 및 표준화
- `prd.generate` — PRD 자동 생성

**Tasks (1개)**
- `tasks.generate` — 작업 생성 및 의존성 관리

**Design (7개)**
- `design.tokens` — 디자인 토큰 생성 (Golden Ratio 기반)
- `design.generator` — 도메인별 컴포넌트 생성
- `design.curation` — OSS/Dribbble 실측 데이터 연동
- `design.map` — 컴포넌트 매핑 및 플로우
- `design.i18n` — 7 locales, RTL 지원
- `design.trend-learning` — 디자인 트렌드 학습 (2020-2026)
- `design.validator` — 5차원 품질 검증

**Dev (3개)**
- `dev.scaffold` — 프로젝트 스캐폴딩 (설계)
- `dev.scaffold.advanced` — 고급 스캐폴딩
- `dev.checklist` — 개발 완료 체크리스트

**Code Generation (4개)**
- `code.backend` — Backend 코드 생성 (FastAPI/Express/Django)
- `code.frontend` — Frontend 코드 생성 (React/Vue/Angular)
- `code.database` — Database 스키마 생성 (PostgreSQL/MongoDB)
- `code.deployment` — Deployment 파일 생성 (Docker/K8s)

**Test (5개)**
- `test.plan` — 테스트 계획 생성
- `test.unit` — 단위 테스트 실행
- `test.integration` — 통합 테스트 실행
- `test.frontend` — Frontend 테스트
- `test.performance` — 성능 테스트

**Ops & Security (3개)**
- `ops.build` — Docker 빌드 실행
- `ops.health` — Health Check 실행
- `security.scan` — 보안 스캔 (bandit, mypy 등)

**Orchestration (6개)**
- `orch.evaluate_quality` — 품질 평가 및 결정
- `orch.decide_next` — 다음 실행 스킬 결정
- `orch.check_schedule` — 일정 확인 및 위험 평가
- `orch.collect_status` — 상태 수집 및 통합
- `orch.record_decision` — 의사결정 기록
- `orch.trigger_roles` — 역할 트리거

**Fixups (1개)**
- `fixups.generate` — PRD 품질 개선 + 자동 수정

---

## 6. Feature Package Standard

### 6.1 Feature Directory Structure
```
features/FEAT-<ID>-<slug>/
├── feature.spec.md              # 필수: 요구사항 정의 (PRD)
├── feature.tasks.md             # 필수: 작업 분해
├── feature.prd.report.json      # PRD health score
├── feature.dependencies.json    # 의존성 정의
├── context.analysis.json        # 도메인 컨텍스트 (feature type 감지)
├── design.tokens.md             # Designer 산출물
├── design.system.json           # 디자인 시스템 전체
├── design-ultimate/             # 최종 디자인 산출물
│   ├── design-tokens-ultimate.json
│   ├── ultimate-design-report.json
│   └── world-class-design-system.css
├── dev.scaffold.md              # Developer 산출물 (설계)
├── dev.structure.json           # 구조 정의
├── test.plan.md                 # Tester 산출물
├── test.cases.json              # 테스트 케이스
├── openapi.json                 # API 문서
├── pipeline-report.json         # 파이프라인 실행 결과
├── pytest.ini                   # pytest 설정
├── .coverage                    # 커버리지 데이터
├── .snapshots/                  # 스테이지별 자동 스냅샷 (롤백용)
├── .github/workflows/           # feature별 CI/CD
├── code/                        # 실제 코드
│   ├── backend/
│   ├── frontend/
│   ├── database/
│   └── deployment/
└── tests/                       # 테스트 코드
```

### 6.2 Approval Safety Lock
`feature.approval.md` 없으면 실행 단계는 금지한다.

---

## 7. 15-Stage Pipeline (v5.9 Final)

```
Stage 1:  PRD 100점 (지능형 분석 + 자동 개선 루프)
Stage 2:  모듈 추출
Stage 3:  기능 분해 (원자 단위)
Stage 4:  Task 생성
Stage 5:  디자인 100점 + 5차원 루프
Stage 5b: 도메인별 컴포넌트 생성
Stage 5c: i18n (7 locales, RTL 지원, WCAG AAA)
Stage 6:  코드 생성 + 품질 루프
Stage 7:  테스트 + Coverage 루프 (≥95%)
Stage 8:  보안 검증 + 자동 수정 (100/100)
Stage 9:  성능 측정 (응답시간)
Stage 10: DB 최적화 (인덱스)
Stage 11: API 문서 (OpenAPI)
Stage 12: 모니터링 (Prometheus + alerting_rules.yml)
Stage 13: 로컬 테스트 (TestClient in-process, verified=True)
Stage 13b:Design QA (contrast, spacing)
Stage 14: CI/CD 배포 (GitHub Actions)
Stage 15: 학습 & 개선 (패턴 저장)
```

**실행:**
```bash
python .vision/scripts/pipeline.py features/FEAT-<ID>
bash .vision/scripts/vision-gate.sh
```

---

## 8. Gate Engine (The Final Judge)

### 8.1 World-Class Gate Criteria (v5.9 Standard)
```
PRD Score:        = 100/100
Security Score:   = 100/100
DB Score:         = 100/100
Monitoring Score: = 100/100
Test Coverage:    ≥ 95%
Performance:      ≥ 90/100
stage13 verified: = True
```

### 8.2 Gate Outputs
- `gate.report.json` — 머신 파싱 가능
- `gate.report.md` — 사람이 읽을 수 있는 요약
- `gate.failures.md` — 실패 원인과 해결책

### 8.3 Enforcement
- Gate는 "권고"가 아니라 "차단" 권한을 가진다
- 예외는 반드시 근거(rationale)와 함께 기록
- 무기한 예외 허용 불가

---

## 9. Dynamic Design System (v5.9)

### 9.1 5-Dimension Scoring

| 차원 | 점수 | 측정 방식 |
|------|------|----------|
| Foundation | 20 | Golden Ratio 1.618, HSL 3계층, Fibonacci spacing |
| Historical Trends | 15 | 2020-2025 연도별 트렌드 커버리지 |
| Latest Trends | 25 | 2026+ 9대 트렌드 + 도메인 특화 |
| Archetype | 15 | 12 브랜드 아키타입 도메인 매칭 |
| Intent + Benchmark | 25 | 도메인 벤치마크 + 서비스 목적 정렬 |

### 9.2 Design Curation Data (`.vision/data/`)
- `oss-patterns.json` — 185개 실측 패턴 (shadcn/Radix/MUI/Ant/Tailwind)
- `dribbble-trends.json` — 29개 트렌드 태그
- `curation-index.json` — 단일 진실 원천

### 9.3 Design Config (`.vision/config/`)
- `design-benchmarks.json` — 도메인별 디자인 벤치마크
- `domains-50-ultimate.json` — 50개 도메인 정의

### 9.4 Design Intelligence (v6.0)
- `evolutionary-design-analyzer.py` — historical_trends 2020-2025 + trends_2026 9개
- 7 locales, RTL 4개 언어, WCAG 2.2 AAA
- 12 Brand Archetypes
- Conversational Design Interface (자연어 → 디자인 시스템)

---

## 10. Execution Abstraction

**Backend Registry:** `.vision/execution/backends.yaml`  
**Execution Policy:** `.vision/execution/policy.yaml`

핵심 원칙:
- network default deny
- high-risk skill은 sandbox + human approval 필수
- diff/audit trail 필수
- secrets scan 필수

---

## 11. Observability & Learning

### 11.1 Telemetry
- 모든 Role/Skill 실행은 run_id로 추적
- `.vision/runs/<run_id>/` — 실행 증거
- 민감정보(secrets/PII)는 절대 로그에 포함 불가

### 11.2 Learning Memory
- `.vision/learn/knowledge.json` — 패턴 저장
- `.vision/learn/design-knowledge.json` — 디자인 패턴
- Update loop는 자동 변경 금지 (PR 제안만 허용)

---

## 12. Quality Standards

### 12.1 Portability
- Windows/Linux/macOS에서 동일 결과
- IDE/모델/클라우드 교체 시 설정만 변경
- 5년 후에도 재현 가능한 구조

### 12.2 Safety
- 승인 없는 위험 작업 구조적 차단
- Secrets 유출 자동 감지
- 모든 변경이 diff/audit 가능

### 12.3 Anti-Patterns (금지)
- ❌ Gate 우회
- ❌ 승인 없는 high-risk 실행
- ❌ PRD health RED 상태에서 pipeline 강행
- ❌ 특정 도구/모델 이름을 계약에 하드코딩
- ❌ 증거 없는 "완료" 선언

---

## 13. Versioning

- **Contracts:** v1.0, v2.0 등 메이저 버전으로만 변경 (breaking change = 새 파일)
- **Skills:** 독립적 버전 관리, `SKILL.md`에 version 필드 필수
- **OS Upgrade:** v1 → v2 migration script 제공, dual-version support 최소 6개월

---

**Document Version:** v5.9  
**Last Updated:** 2026-06-30  
**Next Review:** Phase 6.1 실제 서비스 개발 시작 시점
