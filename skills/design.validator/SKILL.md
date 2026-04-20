# design.validator

**Version:** v1.0
**Type:** Design Quality Validation
**Risk Level:** Low

## What

디자인 시스템의 5차원 품질을 검증하는 스킬입니다.

## Why

- **문제**: 디자인 품질을 주관적으로 평가하는 한계
- **해결**: Foundation/Trends/Archetype/Intent 5차원 자동 측정
- **가치**: 객관적 디자인 품질 보장 (89-100/100)

## Inputs

- **Primary**: `design.tokens.md`
- **Optional**: `design.system.json`, `context.analysis.json`

## Outputs

- **Primary**: `design-quality-report.json`
- **Score**: 5차원 합산 점수 (100점 만점)

## Scoring

| 차원 | 점수 |
|------|------|
| Foundation | 20 |
| Historical Trends | 15 |
| Latest Trends | 25 |
| Archetype | 15 |
| Intent + Benchmark | 25 |

## Examples

```bash
python skills/design.validator/scripts/validate.py features/FEAT-0001
```

## Integration

```yaml
design.validator:
  script: skills/design.validator/scripts/validate.py
  input: design.tokens.md
  output: design-quality-report.json
```
