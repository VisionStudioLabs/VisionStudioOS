# Fixups Generate Skill

**Version:** v1.0  
**Type:** Core Skill  
**Risk Level:** Low  

## What

PRD 품질 문제를 분석하여 구체적인 수정 제안(fixups)을 자동 생성하는 스킬입니다.

## Why

- **문제**: PRD 품질이 낮을 때 개발자가 무엇을 수정해야 할지 명확하지 않음
- **해결**: 구체적이고 실행 가능한 수정 제안을 자동 생성
- **가치**: 품질 개선 시간 단축, 일관된 PRD 표준 유지

## Inputs

- **Primary**: `feature.prd.report.json` (PRD 분석 결과)
- **Secondary**: `feature.spec.md` (원본 PRD)
- **Optional**: `.vision/templates/fixups/` (수정 템플릿)

## Outputs

- **Primary**: `feature.fixups.md` (구체적 수정 제안)
- **Secondary**: `feature.quality.score.json` (품질 점수 추적)

## Safety

- **Risk Level**: Low (분석 및 제안만 생성)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read PRD files, Write fixup suggestions

## Examples

### Input (feature.prd.report.json)
```json
{
  "health": "RED",
  "score": 45,
  "sections": {
    "problem": "BRIEF",
    "acceptance_criteria": "MISSING"
  },
  "warnings": ["Missing acceptance criteria", "Problem section too brief"]
}
```

### Output (feature.fixups.md)
```markdown
# PRD Quality Fixups

## Critical Issues (Must Fix)
- [ ] **Add Acceptance Criteria**: Define specific, testable criteria
- [ ] **Expand Problem Section**: Add user impact and business context

## Improvement Suggestions  
- [ ] **Add User Stories**: Include "As a user, I want..." format
- [ ] **Define Success Metrics**: Add measurable outcomes
```

## Implementation

### Scripts
- `generate.py`: 메인 fixup 생성 로직
- `analyzer.py`: 품질 문제 분석

### Tests
- `test_generate.sh`: 기본 fixup 생성 테스트
- `test_quality.sh`: 품질 점수 계산 테스트

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 30 seconds
- Memory: 256MB

## Integration

### Handler Registry
```yaml
fixups.generate:
  script: skills/fixups.generate/scripts/generate.py
  input: feature.prd.report.json
  output: feature.fixups.md
```

### Gate Integration
- Triggered when PRD health = RED or YELLOW
- Blocks pipeline until fixups are addressed