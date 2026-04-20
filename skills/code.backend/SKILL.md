# Code Backend Skill

**Version:** v1.0  
**Type:** Code Generation  
**Risk Level:** Low

## What

Backend 코드를 자동 생성하는 스킬입니다.

## Why

- **문제**: 수동 Backend 코드 작성 시간 소요
- **해결**: FastAPI/Express/Django 템플릿 기반 자동 생성
- **가치**: 개발 시간 80% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `dev.scaffold.md` (설계 문서)

## Outputs

- **Primary**: `code/backend/` (Backend 코드)
- **Files**: main.py, requirements.txt, Dockerfile

## Tech Stack

- FastAPI (Python)
- Express.js (Node.js)
- Django (Python)

## Examples

```bash
python skills/code.backend/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
code.backend:
  script: skills/code.backend/scripts/generate.py
  input: feature.spec.md
  output: code/backend/
```
