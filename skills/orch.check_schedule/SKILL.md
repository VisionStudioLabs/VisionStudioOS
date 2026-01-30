# orch.check_schedule

## What
프로젝트 일정을 확인하고 지연 위험을 평가합니다.

## Why
- 일정 준수 모니터링
- 지연 위험 조기 감지
- 리소스 재할당 필요성 판단

## Inputs
- **project_timeline**: 프로젝트 타임라인
- **current_progress**: 현재 진행 상황
- **milestones**: 마일스톤 목록

## Outputs
- **schedule_report.json**: 일정 상태 리포트
- **risk_assessment.md**: 위험 평가 결과

## Safety
- 읽기 전용 분석
- 외부 네트워크 접근 불필요

## Evidence
- `outputs/schedule_report.json`
- `outputs/risk_assessment.md`

## Examples
```json
{
  "status": "ON_TRACK",
  "completion": 71,
  "risks": ["resource_constraint"]
}
```