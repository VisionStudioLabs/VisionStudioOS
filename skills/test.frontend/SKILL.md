# Test Frontend Skill

**Version:** v1.0  
**Type:** Testing  
**Risk Level:** Low

## What

Frontend 테스트를 실행하는 스킬입니다.

## Why

- **문제**: UI/UX 테스트 수동 실행 번거로움
- **해결**: Jest/Cypress 자동 실행
- **가치**: UI 버그 조기 발견

## Inputs

- **Primary**: `code/frontend/` (Frontend 코드)
- **Optional**: `tests/` (테스트 파일)

## Outputs

- **Primary**: Frontend 테스트 결과
- **Files**: frontend-test-results.json

## Examples

```bash
python skills/test.frontend/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
test.frontend:
  script: skills/test.frontend/scripts/run.py
  input: code/frontend/
  output: frontend-test-results.json
```
