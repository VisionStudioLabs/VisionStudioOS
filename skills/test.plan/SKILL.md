# Test Plan Skill

**Version:** v1.0  
**Type:** Testing Skill  
**Risk Level:** Low  

## What

PRD와 작업 목록을 기반으로 포괄적인 테스트 계획을 자동 생성하는 스킬입니다.

## Why

- **문제**: 개발 후 테스트 계획을 수립하여 품질 문제 발견이 늦어짐
- **해결**: PRD 기반 사전 테스트 계획 수립으로 품질 게이트 강화
- **가치**: 테스트 커버리지 향상, 버그 조기 발견, 품질 보장

## Inputs

- **Primary**: `feature.spec.md` (PRD 문서)
- **Secondary**: `feature.tasks.md` (개발 작업 목록)
- **Optional**: `design.tokens.md` (UI 컴포넌트 정보)

## Outputs

- **Primary**: `test.plan.md` (포괄적 테스트 계획)
- **Secondary**: `test.cases.json` (구조화된 테스트 케이스)

## Safety

- **Risk Level**: Low (테스트 계획 생성만)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read feature files, Write test plans

## Examples

### Input (feature.spec.md)
```markdown
# Authentication Feature
## Acceptance Criteria
- Users can log in with email/password
- Session persists for 24 hours
- Invalid credentials show error message
```

### Output (test.plan.md)
```markdown
# Test Plan

## Unit Tests
- [ ] Validate email format
- [ ] Test password encryption
- [ ] Verify session creation

## Integration Tests
- [ ] Login flow end-to-end
- [ ] Session persistence across requests
- [ ] Error handling for invalid credentials

## UI Tests
- [ ] Login form validation
- [ ] Error message display
- [ ] Success redirect behavior
```

## Implementation

### Scripts
- `generate.py`: 메인 테스트 계획 생성 로직
- `analyzer.py`: 요구사항 분석 및 테스트 케이스 추출

### Tests
- `test_generate.ps1`: 기본 테스트 계획 생성 테스트
- `test_coverage.ps1`: 테스트 커버리지 검증

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 45 seconds
- Memory: 512MB

## Integration

### Handler Registry
```yaml
test.plan:
  script: skills/test.plan/scripts/generate.py
  input: feature.spec.md
  output: test.plan.md
```

### Gate Integration
- Validates test coverage completeness
- Ensures all acceptance criteria have corresponding tests