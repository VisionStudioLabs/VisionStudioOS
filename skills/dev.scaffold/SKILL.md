# Dev Scaffold Skill

**Version:** v1.0  
**Type:** Development Skill  
**Risk Level:** Medium  

## What

작업 목록과 디자인 토큰을 기반으로 개발 스캐폴드(코드 구조, 컴포넌트 템플릿)를 자동 생성하는 스킬입니다.

## Why

- **문제**: 개발 시작 시 반복적인 보일러플레이트 코드 작성으로 시간 소모
- **해결**: 표준화된 코드 구조와 컴포넌트 템플릿 자동 생성
- **가치**: 개발 착수 시간 단축, 코드 일관성 확보, 베스트 프랙티스 적용

## Inputs

- **Primary**: `feature.tasks.md` (개발 작업 목록)
- **Secondary**: `design.tokens.md` (디자인 시스템)
- **Optional**: `feature.spec.md` (PRD 컨텍스트)

## Outputs

- **Primary**: `dev.scaffold.md` (개발 가이드라인)
- **Secondary**: `dev.structure.json` (코드 구조 정의)

## Safety

- **Risk Level**: Medium (코드 템플릿 생성)
- **Sandbox**: Required
- **Network**: Denied
- **File Access**: Read feature files, Write scaffold templates

## Examples

### Input (feature.tasks.md)
```markdown
## Development Tasks
- [ ] **DEV-001**: Implement authentication logic
- [ ] **DEV-002**: Create user interface components
- [ ] **DEV-003**: Add API integration
```

### Output (dev.scaffold.md)
```markdown
# Development Scaffold

## Project Structure
```
src/
├── components/
│   ├── Auth/
│   └── UI/
├── services/
│   └── api/
└── utils/
```

## Component Templates
### AuthComponent
- Props: user, onLogin, onLogout
- State: isAuthenticated, loading
- Methods: handleLogin, handleLogout

## API Services
### AuthService
- login(credentials)
- logout()
- validateToken()
```

## Implementation

### Scripts
- `generate.py`: 메인 스캐폴드 생성 로직
- `templates.py`: 코드 템플릿 관리

### Tests
- `test_generate.ps1`: 기본 스캐폴드 생성 테스트
- `test_structure.ps1`: 코드 구조 검증

### Policy
- Backend: `local.sandbox` (default)
- Timeout: 60 seconds
- Memory: 512MB

## Integration

### Handler Registry
```yaml
dev.scaffold:
  script: skills/dev.scaffold/scripts/generate.py
  input: feature.tasks.md
  output: dev.scaffold.md
```

### Gate Integration
- Validates scaffold completeness
- Ensures all development tasks have corresponding structure