# dev.checklist

## What
개발 완료 체크리스트를 생성하여 코드 품질, 테스트, 문서화, 보안 검토 항목을 제공합니다.

## Why
- 개발 완료 기준을 명확히 정의
- 코드 리뷰 전 자가 점검 가능
- 품질 게이트 통과를 위한 필수 항목 확인
- 배포 전 위험 요소 사전 식별

## Inputs
- **project_type**: 프로젝트 유형 (web, mobile, api, library)
- **tech_stack**: 기술 스택 정보
- **complexity**: 복잡도 (simple, medium, complex)
- **security_level**: 보안 수준 (low, medium, high)

## Outputs
- **checklist.json**: 구조화된 체크리스트 데이터
- **checklist.md**: 마크다운 형태의 체크리스트
- **quality_gates.json**: 품질 게이트 기준

## Safety
- 읽기 전용 작업 (코드 분석만 수행)
- 외부 네트워크 접근 불필요
- 파일 시스템 변경 없음

## Evidence
체크리스트 생성 후 다음 파일들이 생성됩니다:
- `outputs/checklist.json`
- `outputs/checklist.md`
- `outputs/quality_gates.json`

## Examples

### Input
```json
{
  "project_type": "web",
  "tech_stack": ["React", "Node.js", "PostgreSQL"],
  "complexity": "medium",
  "security_level": "high"
}
```

### Output
```json
{
  "categories": [
    {
      "name": "Code Quality",
      "items": [
        "ESLint 규칙 통과",
        "TypeScript 타입 검사 통과",
        "코드 커버리지 80% 이상"
      ]
    },
    {
      "name": "Security",
      "items": [
        "SQL Injection 방어 확인",
        "XSS 방어 확인",
        "인증/인가 로직 검토"
      ]
    }
  ]
}
```