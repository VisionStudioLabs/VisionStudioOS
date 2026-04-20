# design.i18n

**Version:** v1.0
**Type:** Design Internationalization
**Risk Level:** Low

## What

7개 locale 및 RTL 언어를 지원하는 디자인 국제화 스킬입니다.

## Why

- **문제**: 다국어/RTL 지원을 수동으로 처리하는 복잡성
- **해결**: 7 locales (ar, he, zh, ja, ko, th, en) 자동 생성, WCAG AAA 준수
- **가치**: 글로벌 서비스 출시 준비 시간 90% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `design.tokens.md`

## Outputs

- **Primary**: `design-i18n-report.json`
- **Locales**: ar, he, zh, ja, ko, th, en (RTL 4개 언어 포함)

## Examples

```bash
python skills/design.i18n/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
design.i18n:
  script: skills/design.i18n/scripts/generate.py
  input: feature.spec.md
  output: design-i18n-report.json
```
