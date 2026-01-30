# orch.evaluate_quality

## What
프로젝트 품질을 평가하여 다음 단계 결정을 위한 품질 점수와 개선 권장사항을 제공합니다.

## Why
- 객관적인 품질 기준으로 프로젝트 상태 평가
- 다음 단계 진행 여부 결정 지원
- 품질 개선이 필요한 영역 식별
- 릴리즈 준비도 평가

## Inputs
- **artifacts**: 평가할 아티팩트 목록
- **quality_criteria**: 품질 평가 기준
- **threshold**: 통과 임계값 (0-100)
- **context**: 프로젝트 컨텍스트 정보

## Outputs
- **quality_report.json**: 상세 품질 평가 결과
- **recommendations.md**: 개선 권장사항
- **decision.json**: 다음 단계 진행 결정

## Safety
- 읽기 전용 평가 (파일 변경 없음)
- 외부 네트워크 접근 불필요
- 평가 기준에 따른 객관적 판단

## Evidence
품질 평가 후 다음 파일들이 생성됩니다:
- `outputs/quality_report.json`
- `outputs/recommendations.md`
- `outputs/decision.json`

## Examples

### Input
```json
{
  "artifacts": ["prd.md", "tasks.json", "design.tokens.json"],
  "quality_criteria": {
    "completeness": 80,
    "consistency": 90,
    "clarity": 85
  },
  "threshold": 75,
  "context": "feature development"
}
```

### Output
```json
{
  "overall_score": 82,
  "decision": "PROCEED",
  "scores": {
    "completeness": 85,
    "consistency": 88,
    "clarity": 75
  },
  "recommendations": [
    "Improve clarity in design specifications",
    "Add missing edge case handling"
  ]
}
```