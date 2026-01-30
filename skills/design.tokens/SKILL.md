# Design Tokens Skill

**Version:** v1.0  
**Type:** Design Skill  
**Risk Level:** Low  

## What

PRD와 작업 분석을 기반으로 디자인 토큰(색상, 타이포그래피, 간격 등)을 자동 생성하는 스킬입니다.

## Why

- **문제**: 개발 시작 전 디자인 시스템 정의가 누락되어 일관성 없는 UI 구현
- **해결**: PRD 컨텍스트 기반 표준 디자인 토큰 자동 생성
- **가치**: 디자인-개발 간 일관성 확보, 초기 설계 시간 단축

## Inputs

- **Primary**: `feature.spec.md` (PRD 문서)
- **Secondary**: `feature.tasks.md` (작업 목록)
- **Optional**: `.vision/templates/design/` (디자인 템플릿)

## Outputs

- **Primary**: `design.tokens.md` (디자인 토큰 정의)
- **Secondary**: `design.system.json` (구조화된 토큰 데이터)

## Safety

- **Risk Level**: Low (디자인 가이드라인 생성만)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read PRD/tasks, Write design files

## Examples

### Input (feature.spec.md)
```markdown
# Authentication Feature
## Problem
Users need secure login system
## Solution
OAuth-based authentication with modern UI
```

### Output (design.tokens.md)
```markdown
# Design Tokens

## Colors
- Primary: #007bff (Brand Blue)
- Success: #28a745 (Green)
- Error: #dc3545 (Red)

## Typography
- Heading: 24px, Bold, Inter
- Body: 16px, Regular, Inter
- Caption: 14px, Regular, Inter

## Spacing
- xs: 4px, sm: 8px, md: 16px, lg: 24px, xl: 32px
```

## Implementation

### Scripts
- `generate.py`: 메인 토큰 생성 로직
- `templates.py`: 디자인 템플릿 관리

### Tests
- `test_generate.ps1`: 기본 토큰 생성 테스트
- `test_consistency.ps1`: 토큰 일관성 테스트

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 30 seconds
- Memory: 256MB

## Integration

### Handler Registry
```yaml
design.tokens:
  script: skills/design.tokens/scripts/generate.py
  input: feature.spec.md
  output: design.tokens.md
```

### Gate Integration
- Validates token completeness and consistency
- Ensures design system coverage