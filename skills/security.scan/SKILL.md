# Security Scan Skill

**Version:** v1.0  
**Type:** Security  
**Risk Level:** Low

## What

보안 취약점을 스캔하는 스킬입니다.

## Why

- **문제**: 보안 취약점 수동 검사 어려움
- **해결**: 자동 보안 스캔 (bandit, safety)
- **가치**: 보안 이슈 사전 방지

## Inputs

- **Primary**: `code/` (소스 코드)
- **Optional**: `requirements.txt` (의존성)

## Outputs

- **Primary**: 보안 스캔 결과
- **Files**: security-report.json

## Examples

```bash
python skills/security.scan/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
security.scan:
  script: skills/security.scan/scripts/run.py
  input: code/
  output: security-report.json
```
