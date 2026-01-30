# Feature Spec (PRD)

## 1. One-liner
PRD 한 장을 입력하면 Feature Pack(Task/Scaffold)을 생성하는 Studio OS 기능

## 2. User & Problem
- User: Studio OS 사용자 (개발자/기획자)
- Pain: 매번 PRD → 작업 분해 → 구조 설계를 반복함
- Why now: AI가 생성 속도를 담당할 수 있는 시점

## 3. Goals / Non-Goals
- Goals
  - PRD 한 장(feature.spec.md)만으로 표준 산출물(Tasks/Fixups/Design/Dev/Test)을 생성한다.
  - handler/버전 규약 불일치로 인한 파이프라인 중단을 gate에서 사전에 차단한다.
  - PRD가 RED일 때 “fixups loop”를 강제하여 품질을 반복적으로 끌어올린다.
- Non-Goals
  - 실제 애플리케이션 코드/컴포넌트 생성
  - 외부 API 연동 기반 리서치/크롤링 자동화
  - CI/CD 배포 자동화 자체 구현

## 4. UX Flow
1) 작성: 사용자가 feature.spec.md를 작성한다.
2) 검증: VISION_FEATURE_DIR=<feature_dir> vision gate로 스킬/역할/YAML 정합성을 검증한다.
3) 생성: vision run-role role.pipeline.pdd <feature_dir>로 산출물을 생성한다.
4) 보정: PRD가 RED이면 feature.fixups.md를 기준으로 최소 1개 이상을 해결하고 - [x]로 체크한다.
5) 반복: gate를 통과할 때까지 3~4를 반복한다.

## 5. Data / API
- Input: feature.spec.md
- Intermediate: feature.prd.report.json
- Outputs: feature.tasks.md, feature.fixups.md, design.tokens.md, design.map.md, dev.scaffold.md, dev.checklist.md, test.plan.md
- External API: 없음(로컬 파일 기반)

## 6. Security & Privacy
- 산출물/로그에 민감정보(API 키, 토큰, 비밀번호 등)가 포함되지 않아야 한다.
- secrets scan을 통과해야 한다.
- run artifacts에는 필요한 메타(status/paths)만 기록한다.

## 7. Acceptance Criteria
- PRD를 기준으로 tasks가 자동 생성된다
- 생성 결과는 Feature Pack 구조를 따른다

## 8. Test Plan
- Unit: PRD normalize 필수 섹션/필드 검증, handler 매핑 검증
- Integration: role.pipeline.pdd E2E 실행으로 산출물 생성 검증
- Smoke: gate PASS 및 기본 커맨드 동작 확인

## 9. Release Plan
- Feature 폴더 단위로 적용(VISION_FEATURE_DIR 기반)
- templates → agents sync 이후 gate/pipeline 실행으로 검증
- 문제 발생 시 .vision/bin/vision 및 templates/skills를 이전 커밋으로 롤백

## Feature Meta
- id: FEAT-0001-feature-pack-generator
- owner: Aion Kang
- status: shipped

## Problem / Why now
- problem: PRD → 작업 분해 → 구조 설계를 매번 반복하며, YAML/handler 규약 불일치로 파이프라인이 자주 중단되어 수동 수정 비용이 발생한다.
- why_now: Studio OS를 문서 생성기가 아니라 “품질 게이트가 있는 실행 시스템”으로 운영하기 위해 PRD→Tasks→Fixups 루프가 자동으로 안정 동작해야 한다.

## Users & Journey
- primary_user: Studio OS 사용자(개발자/기획자)
- primary_journey: feature.spec.md 작성 → gate 실행 → pipeline 실행 → feature.fixups.md 반영(- [x]) → 재실행 → 산출물 기반 개발 착수

## Scope
### In Scope
- PRD 기반 표준 산출물(feature.tasks.md / feature.fixups.md / design.* / dev.* / test.plan.md) 자동 생성
- PRD health가 RED일 때 lock 및 fixups-check 정책 적용
- run artifacts를 단일 run_id에 기록하여 재현 가능한 실행 로그 확보
### Out of Scope
- 실제 앱/서비스 코드 생성
- 외부 API 기반 리서치/크롤링 자동화
- CI/CD 배포 자동화 구현

## User Stories
- As a Studio OS 사용자, I want PRD 한 장으로 Feature Pack 산출물을 생성하여 초기 설계 시간을 절감하고 싶다.
- As a Repo maintainer, I want gate가 handler/YAML 정합성과 PRD 품질을 강제하여 실패 비용을 줄이고 싶다.

## Acceptance Criteria
- Given 유효한 feature_dir가 제공되면 When pipeline을 실행 Then 7개 산출물이 해당 feature_dir에 생성된다.
- Given PRD health가 RED이면 When gate fixups-check 실행 Then feature.fixups.md에서 최소 1개 - [x]가 없으면 실패한다.
- Given 레지스트리에 없는 handler가 설정되면 Then 명확한 오류 메시지로 실패한다.

## Non-Functional Requirements
- security: 산출물/로그에 민감정보(API 키, 토큰 등)가 포함되지 않아야 하며 secrets scan을 통과해야 한다.
- performance: 로컬 기준 gate는 10초 내, pipeline은 30초 내 완료를 목표로 한다.
- portability: Windows Git Bash 및 Linux에서 동일한 결과가 재현되어야 한다.

## Dependencies / Risks
dependencies:
  - Docker
  - Node.js
  - Python
  - Bash
  - .vision/bin/vision
  - handler registry: gen-tasks, gen-fixups
risks:
  - OS별 경로 차이로 portability 경고가 실제 실패로 전환될 수 있음
  - YAML handler와 registry 키 불일치 시 파이프라인 중단
  - 섹션 중복/빈칸으로 PRD health가 RED로 유지될 수 있음

## Rollout Plan
rollout_steps:
  - feature 폴더 단위로 적용(VISION_FEATURE_DIR 기반)
  - templates → agents sync 후 gate/pipeline 실행 검증
rollback_plan:
  - .vision/bin/vision 및 templates/skills를 이전 커밋으로 되돌림

## Observability
logs:
  - run_id
  - role/skill status
  - outputs
  - failure reason
metrics:
  - gate duration
  - pipeline duration
  - fail count(by skill)
  - fixups completed count

## Test Plan
unit_tests:
  - prd.normalize가 필수 필드 누락을 report.json warnings에 반영하는지
integration_tests:
  - role.pipeline.pdd E2E 실행으로 산출물 생성 검증
smoke_tests:
  - gate PASS 및 기본 커맨드 동작 확인
