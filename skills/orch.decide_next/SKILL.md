# orch.decide_next

## What
현재 프로젝트 상태를 분석하여 다음에 실행할 최적의 스킬을 결정합니다.

## Why
- 워크플로우 자동화를 위한 지능적 라우팅
- 프로젝트 상태 기반 최적 경로 선택
- 병목 지점 식별 및 우선순위 결정
- 효율적인 리소스 할당

## Inputs
- **current_state**: 현재 프로젝트 상태
- **available_skills**: 사용 가능한 스킬 목록
- **quality_report**: 품질 평가 결과
- **constraints**: 실행 제약 조건

## Outputs
- **next_action.json**: 다음 실행할 액션 정보
- **workflow_plan.md**: 워크플로우 계획
- **priority_matrix.json**: 우선순위 매트릭스

## Safety
- 읽기 전용 분석 (상태 변경 없음)
- 외부 네트워크 접근 불필요
- 결정 로직만 수행

## Evidence
결정 완료 후 다음 파일들이 생성됩니다:
- `outputs/next_action.json`
- `outputs/workflow_plan.md`
- `outputs/priority_matrix.json`

## Examples

### Input
```json
{
  "current_state": "prd_complete",
  "available_skills": ["gen.tasks", "design.tokens", "dev.scaffold"],
  "quality_report": {"score": 85, "decision": "PROCEED"},
  "constraints": {"time_limit": 300, "parallel": false}
}
```

### Output
```json
{
  "next_skill": "gen.tasks",
  "reason": "PRD complete, ready for task generation",
  "confidence": 0.9,
  "estimated_time": 120,
  "dependencies": []
}
```