# Tasks Generate Skill

**Version:** v1.0  
**Type:** Core Skill  
**Risk Level:** Medium  

## What

PRD 문서를 기반으로 실행 가능한 작업 목록(tasks)을 자동 생성하는 스킬입니다.

## Why

- **문제**: PRD에서 구체적인 개발 작업으로 분해하는 과정이 수동적이고 일관성 없음
- **해결**: 표준화된 작업 템플릿 기반으로 자동 생성, 우선순위 및 의존성 포함
- **가치**: 개발 착수 시간 단축, 작업 누락 방지, 일관된 작업 구조

## Inputs

- **Primary**: `feature.prd.report.json` (정규화된 PRD 분석 결과)
- **Secondary**: `feature.spec.md` (원본 PRD)
- **Optional**: `.vision/templates/tasks/` (작업 템플릿)

## Outputs

- **Primary**: `feature.tasks.md` (구조화된 작업 목록)
- **Secondary**: `feature.dependencies.json` (작업 의존성 그래프)

## Safety

- **Risk Level**: Medium (파일 생성, 템플릿 기반)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read PRD files, Write task files

## Examples

### Input (feature.prd.report.json)
```json
{
  "health": "GREEN",
  "sections": {
    "problem": "PASS",
    "solution": "PASS",
    "acceptance_criteria": "PASS"
  }
}
```

### Output (feature.tasks.md)
```markdown
# Feature Tasks

## Planning Tasks
- [ ] **PLAN-001**: Review PRD and acceptance criteria
- [ ] **PLAN-002**: Create technical design document

## Development Tasks  
- [ ] **DEV-001**: Implement core authentication logic
- [ ] **DEV-002**: Add OAuth provider integration

## Testing Tasks
- [ ] **TEST-001**: Write unit tests for auth module
- [ ] **TEST-002**: Create integration test suite
```

## Implementation

### Scripts
- `generate.py`: 메인 작업 생성 로직
- `templates.py`: 작업 템플릿 관리

### Tests
- `test_generate.sh`: 기본 작업 생성 테스트
- `test_dependencies.sh`: 의존성 그래프 테스트

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 60 seconds
- Memory: 512MB

## Integration

### Handler Registry
```yaml
tasks.generate:
  script: skills/tasks.generate/scripts/generate.py
  input: feature.prd.report.json
  output: feature.tasks.md
```

### Gate Integration
- Requires GREEN PRD health status
- Validates task structure and completeness