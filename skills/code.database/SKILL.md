# Code Database Skill

**Version:** v1.0  
**Type:** Code Generation  
**Risk Level:** Medium

## What

Database 스키마를 자동 생성하는 스킬입니다.

## Why

- **문제**: 수동 스키마 작성 및 관계 설정 복잡
- **해결**: PostgreSQL/MongoDB 스키마 자동 생성
- **가치**: 데이터 모델링 시간 70% 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD)
- **Optional**: `dev.scaffold.md` (데이터 모델)

## Outputs

- **Primary**: `code/database/` (스키마 파일)
- **Files**: schema.sql, schema.js

## Tech Stack

- PostgreSQL (SQL)
- MongoDB (NoSQL)

## Examples

```bash
python skills/code.database/scripts/generate.py features/FEAT-0001
```

## Integration

```yaml
code.database:
  script: skills/code.database/scripts/generate.py
  input: feature.spec.md
  output: code/database/
```
