# Test Integration Skill

**Version:** v1.0  
**Type:** Testing  
**Risk Level:** Medium

## What

통합 테스트를 실행하는 스킬입니다.

## Why

- **문제**: 컴포넌트 간 통합 검증 필요
- **해결**: API/DB 통합 테스트 자동 실행
- **가치**: 버그 조기 발견

## Inputs

- **Primary**: `code/` (전체 코드베이스)
- **Optional**: `docker-compose.yml` (테스트 환경)

## Outputs

- **Primary**: 통합 테스트 결과
- **Files**: integration-test-results.json

## Examples

```bash
python skills/test.integration/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
test.integration:
  script: skills/test.integration/scripts/run.py
  input: code/
  output: integration-test-results.json
```
