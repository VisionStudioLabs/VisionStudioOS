# design.generator

**Version:** v1.0
**Type:** Design Generation
**Risk Level:** Low

## What

도메인별 UI 컴포넌트를 자동 생성하는 스킬입니다.

## Why

- **문제**: 도메인마다 다른 컴포넌트 패턴을 수동으로 정의하는 비용
- **해결**: feature type 감지 후 도메인 특화 컴포넌트 자동 생성
- **가치**: 컴포넌트 설계 시간 80% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `context.analysis.json` (도메인 컨텍스트)

## Outputs

- **Primary**: `design-generator-report.json`
- **Files**: 도메인별 컴포넌트 정의 (5개/domain)

## Examples

```bash
python skills/design.generator/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
design.generator:
  script: skills/design.generator/scripts/generate.py
  input: feature.spec.md
  output: design-generator-report.json
```
