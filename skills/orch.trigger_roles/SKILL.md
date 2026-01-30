# orch.trigger_roles

## What
역할별 작업을 트리거하고 실행 순서를 조정합니다.

## Why
- 워크플로우 자동화
- 역할 간 협업 조정
- 효율적인 작업 분배

## Inputs
- **roles**: 트리거할 역할 목록
- **sequence**: 실행 순서
- **context**: 실행 컨텍스트

## Outputs
- **trigger_plan.json**: 트리거 계획
- **execution_order.md**: 실행 순서

## Safety
- 계획 수립만 수행
- 실제 실행은 별도 승인 필요

## Evidence
- `outputs/trigger_plan.json`
- `outputs/execution_order.md`