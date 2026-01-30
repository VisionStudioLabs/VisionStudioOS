# orch.record_decision

## What
의사결정 내역을 기록하고 추적 가능한 로그를 생성합니다.

## Why
- 의사결정 투명성 확보
- 감사 추적 가능성
- 학습 및 개선 기반 제공

## Inputs
- **decision**: 결정 내용
- **rationale**: 결정 근거
- **stakeholders**: 관련 이해관계자

## Outputs
- **decision_log.json**: 결정 로그
- **audit_trail.md**: 감사 추적

## Safety
- 로그 기록만 수행
- 외부 네트워크 접근 불필요

## Evidence
- `outputs/decision_log.json`
- `outputs/audit_trail.md`