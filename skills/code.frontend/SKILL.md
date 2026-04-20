# Code Frontend Skill

**Version:** v1.0  
**Type:** Code Generation  
**Risk Level:** Low

## What

Frontend 코드를 자동 생성하는 스킬입니다.

## Why

- **문제**: 수동 Frontend 코드 작성 시간 소요
- **해결**: React/Vue/Angular 템플릿 기반 자동 생성
- **가치**: 개발 시간 80% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `design.tokens.md` (디자인 토큰)

## Outputs

- **Primary**: `code/frontend/` (Frontend 코드)
- **Files**: App.jsx, package.json

## Tech Stack

- React (JavaScript/TypeScript)
- Vue.js
- Angular

## Examples

```bash
python skills/code.frontend/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
code.frontend:
  script: skills/code.frontend/scripts/generate.py
  input: feature.spec.md
  output: code/frontend/
```
