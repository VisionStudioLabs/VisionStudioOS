# Dev Scaffold Advanced Skill

**Version:** v1.0  
**Type:** Development  
**Risk Level:** Low

## What

고급 프로젝트 스캐폴딩을 생성하는 스킬입니다.

## Why

- **문제**: 복잡한 프로젝트 구조 설정 어려움
- **해결**: 마이크로서비스/모노레포 자동 생성
- **가치**: 초기 설정 시간 80% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `architecture-config.yaml`

## Outputs

- **Primary**: `dev.scaffold.advanced.md`
- **Files**: 고급 프로젝트 구조

## Examples

```bash
python skills/dev.scaffold.advanced/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
dev.scaffold.advanced:
  script: skills/dev.scaffold.advanced/scripts/generate.py
  input: feature.spec.md
  output: dev.scaffold.advanced.md
```
