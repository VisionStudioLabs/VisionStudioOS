# Skill Package Specification (v1.0)

## Purpose
프롬프트가 아니라 **Skill(재사용 가능한 작업 단위)** 이 자산이 되도록,
Skill의 구조/문서/테스트/정책 연결 방식을 고정한다.

## Skill Definition
Skill은 “특정 입력을 받아, 예측 가능한 출력과 증거를 남기는 작업 모듈”이다.
Skill은 Role에 의해 호출되고, Policy와 Gate의 통제를 받는다.

## Required Package Structure
각 Skill 패키지는 최소 아래 구조를 만족해야 한다.

- skills/<skill_name>/
  - SKILL.md
  - policy.yaml (또는 상위 정책을 참조하는 명시)
  - scripts/ (선택, 허용 조건 충족 시)
  - tests/ (최소 1개)
  - outputs/ (선택, 샘플/스냅샷)

## SKILL.md (Required)
SKILL.md에는 반드시 아래가 포함되어야 한다.
- What: 이 Skill이 무엇을 하는가 (1~3문장)
- Why: 왜 존재하는가 (재사용 이유)
- Inputs: 필수 입력과 형식
- Outputs: 생성/수정 파일과 포맷
- Safety: 위험 요소, 금지 사항, 기본 제한(네트워크/비밀/파괴적 변경 등)
- Evidence: 실행 시 남겨야 하는 증거(로그/리포트/diff 등)
- Examples: 최소 1개 예시

## policy.yaml Meaning
policy.yaml은 “이 Skill이 어떤 실행 환경에서 허용되는가”를 선언한다.
- risk_level: low | medium | high
- allowed_backends: 실행 가능한 backend 목록
- network: default deny (원칙)
- requires_approval: true/false
- requires_diff: true/false
- requires_audit_log: true/false

## scripts/ Allow Rules
scripts/가 존재할 경우:
- 파괴적 명령(rm -rf, destructive ops 등) 금지
- 외부 네트워크 호출 기본 금지(예외는 rationale+allowlist)
- 실행 결과가 Gate에서 검증 가능한 형태로 남아야 한다

## tests Minimum Bar
tests/는 최소 1개 이상이며, 아래 중 하나를 만족해야 한다.
- 입력 → 출력 파일 생성/검증
- 포맷/스키마 검증
- 금지 행위/정책 위반 검출

## Non-Goals
- Skill 구현 언어/프레임워크 강제
- “최적의 프롬프트” 정의
