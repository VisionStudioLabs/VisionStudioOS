# Ops Health Skill

**Version:** v1.0  
**Type:** Operations  
**Risk Level:** Low

## What

서비스 Health Check를 실행하는 스킬입니다.

## Why

- **문제**: 서비스 상태 수동 확인 번거로움
- **해결**: 자동 Health Check
- **가치**: 장애 조기 발견

## Inputs

- **Primary**: 서비스 URL
- **Optional**: `health-config.yaml`

## Outputs

- **Primary**: Health Check 결과
- **Files**: health-report.json

## Examples

```bash
python skills/ops.health/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
ops.health:
  script: skills/ops.health/scripts/run.py
  input: service-url
  output: health-report.json
```
