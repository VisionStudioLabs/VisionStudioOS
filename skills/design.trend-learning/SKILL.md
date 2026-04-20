# Design Trend Learning Skill

**Version:** v1.0  
**Type:** Design  
**Risk Level:** Low

## What

디자인 트렌드를 학습하고 분석하는 스킬입니다.

## Why

- **문제**: 최신 디자인 트렌드 파악 어려움
- **해결**: AI 기반 트렌드 분석
- **가치**: 최신 디자인 적용

## Inputs

- **Primary**: 디자인 소스 (Dribbble, Behance)
- **Optional**: `trend-config.yaml`

## Outputs

- **Primary**: 트렌드 분석 결과
- **Files**: trend-report.json

## Examples

```bash
python skills/design.trend-learning/scripts/trend-analyzer.py
```

## Integration

```yaml
design.trend-learning:
  script: skills/design.trend-learning/scripts/trend-analyzer.py
  output: trend-report.json
```
