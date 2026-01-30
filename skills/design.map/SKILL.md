# Design Map Skill

**Version:** v1.0  
**Type:** Design Skill  
**Risk Level:** Low  

## What

디자인 토큰과 개발 스캐폴드를 기반으로 UI 컴포넌트 맵과 사용자 플로우를 자동 생성하는 스킬입니다.

## Why

- **문제**: 디자인 토큰과 개발 구조 간 연결이 명확하지 않아 일관성 부족
- **해결**: 자동화된 디자인 맵으로 컴포넌트-토큰 매핑 및 사용자 플로우 시각화
- **가치**: 디자인-개발 간 일관성 확보, UI/UX 플로우 명확화

## Inputs

- **Primary**: `design.tokens.md` (디자인 토큰)
- **Secondary**: `dev.scaffold.md` (개발 구조)
- **Optional**: `feature.tasks.md` (작업 컨텍스트)

## Outputs

- **Primary**: `design.map.md` (디자인 맵)
- **Secondary**: `design.flow.json` (사용자 플로우 데이터)

## Safety

- **Risk Level**: Low (디자인 문서 생성만)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read design/dev files, Write design maps

## Examples

### Input (design.tokens.md + dev.scaffold.md)
```markdown
# Design Tokens
## Colors
- Primary: #007bff
- Secondary: #6c757d

# Dev Scaffold  
## Components
- LoginComponent
- DashboardComponent
```

### Output (design.map.md)
```markdown
# Design Map

## Component-Token Mapping
### LoginComponent
- Colors: Primary, Secondary
- Typography: Body, Caption
- Spacing: md, lg

## User Flow
1. Landing → Login Form
2. Login Form → Dashboard
3. Dashboard → Feature Pages
```

## Implementation

### Scripts
- `generate.py`: 메인 디자인 맵 생성 로직
- `mapper.py`: 컴포넌트-토큰 매핑

### Tests
- `test_generate.ps1`: 기본 맵 생성 테스트
- `test_mapping.ps1`: 매핑 정확성 테스트

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 30 seconds
- Memory: 256MB

## Integration

### Handler Registry
```yaml
design.map:
  script: skills/design.map/scripts/generate.py
  input: design.tokens.md
  output: design.map.md
```

### Gate Integration
- Validates design consistency
- Ensures component-token alignment