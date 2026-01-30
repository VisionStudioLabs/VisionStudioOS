# PRD Normalize Skill

**Version:** v1.0  
**Type:** Core Skill  
**Risk Level:** Low  

## What

PRD 문서를 표준 형식으로 정규화하고 품질을 검증하는 스킬입니다.

## Why

- **문제**: PRD 문서가 일관성 없는 형식으로 작성되어 후속 처리가 어려움
- **해결**: 표준 섹션 구조 강제, 필수 필드 검증, 품질 점수 산출
- **가치**: 자동화된 Task 생성의 전제 조건 확보

## Inputs

- **Primary**: `feature.spec.md` (PRD 문서)
- **Optional**: `.vision/templates/feature/feature.spec.template.md` (템플릿)

## Outputs

- **Primary**: `feature.prd.report.json` (정규화 결과 + 품질 점수)
- **Secondary**: `feature.fixups.md` (품질 개선 제안)

## Safety

- **Risk Level**: Low (읽기 전용 분석)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read-only to feature directory

## Examples

### Input (feature.spec.md)
```markdown
# Feature Spec
## Problem
사용자가 로그인할 수 없음
## Solution  
OAuth 구현
```

### Output (feature.prd.report.json)
```json
{
  "health": "RED",
  "score": 45,
  "sections": {
    "problem": "PASS",
    "solution": "WARN", 
    "acceptance_criteria": "MISSING"
  },
  "warnings": ["Missing acceptance criteria", "Solution too brief"]
}
```

## Implementation

### Scripts
- `normalize.py`: 메인 정규화 로직
- `validate.py`: 품질 검증 로직

### Tests
- `test_normalize.sh`: 기본 정규화 테스트
- `test_quality.sh`: 품질 점수 계산 테스트

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 30 seconds
- Memory: 256MB

## Integration

### Handler Registry
```yaml
prd.normalize:
  script: skills/prd.normalize/scripts/normalize.py
  input: feature.spec.md
  output: feature.prd.report.json
```

### Gate Integration
- Required before task generation
- Blocks pipeline if health = RED and no fixups completed