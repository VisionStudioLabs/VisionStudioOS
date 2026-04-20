# Test Unit Skill

**Version:** v1.0  
**Type:** Testing  
**Risk Level:** Low

## What

단위 테스트를 실행하는 스킬입니다.

## Why

- **문제**: 수동 테스트 실행 번거로움
- **해결**: pytest/jest 자동 실행
- **가치**: 테스트 시간 50% 단축

## Inputs

- **Primary**: `code/` (소스 코드)
- **Optional**: `tests/` (테스트 파일)

## Outputs

- **Primary**: 테스트 결과 리포트
- **Files**: test-results.json

## Examples

```bash
python skills/test.unit/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
test.unit:
  script: skills/test.unit/scripts/run.py
  input: code/
  output: test-results.json
```
