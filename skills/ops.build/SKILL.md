# Ops Build Skill

**Version:** v1.0  
**Type:** Operations  
**Risk Level:** Medium

## What

Docker 이미지를 빌드하는 스킬입니다.

## Why

- **문제**: 수동 빌드 프로세스 복잡
- **해결**: Docker 빌드 자동화
- **가치**: 배포 시간 60% 단축

## Inputs

- **Primary**: `Dockerfile`
- **Optional**: `docker-compose.yml`

## Outputs

- **Primary**: Docker 이미지
- **Files**: build-report.json

## Examples

```bash
python skills/ops.build/scripts/run.py features/FEAT-0001
```

## Integration

```yaml
ops.build:
  script: skills/ops.build/scripts/run.py
  input: Dockerfile
  output: docker-image
```
