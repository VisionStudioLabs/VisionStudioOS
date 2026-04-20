# Test Performance Skill

**Version:** v1.0  
**Type:** Testing  
**Risk Level:** Low

## What

성능 테스트를 실행하는 스킬입니다.

## Why

- **문제**: 성능 병목 조기 발견 필요
- **해결**: 응답 시간/처리량 자동 측정
- **가치**: 성능 이슈 사전 방지

## Inputs

- **Primary**: `code/` (실행 가능한 코드)
- **Optional**: `performance-config.yaml`

## Outputs

- **Primary**: 성능 테스트 결과
- **Files**: performance-report.json

## Examples

```bash
python skills/test.performance/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
test.performance:
  script: skills/test.performance/scripts/run.py
  input: code/
  output: performance-report.json
```
