# Code Deployment Skill

**Version:** v1.0  
**Type:** Code Generation  
**Risk Level:** Low

## What

Deployment 설정 파일을 자동 생성하는 스킬입니다.

## Why

- **문제**: Docker/K8s 설정 복잡
- **해결**: 템플릿 기반 자동 생성
- **가치**: 배포 설정 시간 90% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `dev.scaffold.md` (인프라 설계)

## Outputs

- **Primary**: `code/deployment/` (배포 파일)
- **Files**: docker-compose.yml, Dockerfile, .github/workflows/

## Tech Stack

- Docker
- Kubernetes
- GitHub Actions

## Examples

```bash
python skills/code.deployment/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
code.deployment:
  script: skills/code.deployment/scripts/generate.py
  input: feature.spec.md
  output: code/deployment/
```
