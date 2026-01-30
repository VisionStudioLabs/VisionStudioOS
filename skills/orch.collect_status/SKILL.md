# orch.collect_status

## What
프로젝트 전체 상태를 수집하고 통합 리포트를 생성합니다.

## Why
- 전체 프로젝트 가시성 확보
- 상태 통합 및 요약
- 의사결정 지원 정보 제공

## Inputs
- **components**: 수집할 컴포넌트 목록
- **metrics**: 수집할 메트릭 목록

## Outputs
- **status_report.json**: 통합 상태 리포트
- **dashboard.md**: 대시보드 요약

## Safety
- 읽기 전용 수집
- 외부 네트워크 접근 불필요

## Evidence
- `outputs/status_report.json`
- `outputs/dashboard.md`

## Examples
```json
{
  "overall_health": "GOOD",
  "components": 10,
  "active_issues": 2
}
```