# Role Contract (v1.0)

## Purpose
Vision OS에서 Role은 “권한”이 아니라 “책임과 산출물의 경계”임을 고정한다.
Role은 사람이든 에이전트든 동일한 계약을 따른다.

## Final Roles (v1.0)
Vision OS의 v1 Role은 아래 9개로 고정한다.

- Orchestrator
- Planner
- Designer
- Developer
- Tester
- Securer
- Operator
- Approver
- Documenter

## Guarantees (Must)
- 모든 Role은 **명확한 입력/출력(artifact)** 을 가진다.
- 어떤 Role도 “승인 없이 실행”할 수 없다. (Approval/Policy/Gate의 통제)
- Role 간 핸드오프는 문서/파일로 남아야 하며, 구두/암묵적 전달을 허용하지 않는다.
- Orchestrator는 “조율/흐름 관리” 역할이며, 구현 책임을 가져가지 않는다.

## Role Responsibilities (Minimum)
각 Role은 최소 아래를 책임진다.

### Orchestrator
- 전체 흐름 조율, 상태 수집, 다음 단계 제안
- 실행이 아닌 “결정과 요청”을 만든다

### Planner
- 요구사항을 작업 단위로 분해하고 일정/의존성/우선순위를 만든다
- feature.tasks.md / schedule 등을 산출한다

### Designer
- UX/IA/디자인 토큰/설계 산출물을 만든다
- design.map / design.tokens 등의 산출물을 만든다

### Developer
- 구현(코드/구성)과 로컬 검증을 수행한다
- 변경은 항상 diff/audit 가능해야 한다

### Tester
- 테스트 전략/케이스/TDD 기준을 만든다
- 테스트는 Gate에서 재현 가능해야 한다

### Securer
- 보안 요구사항/위험/완화책을 정의하고 변경 사항을 검토한다
- secrets, 권한, 네트워크, 데이터 노출을 우선적으로 본다

### Operator
- 운영 관점의 안정성/관측성/배포 가능성을 검토한다
- runbook, monitoring, rollback, portability를 우선한다

### Approver
- 실행 승인(Go/No-Go) 권한을 가진다
- 승인 서명 없이는 run-role/변경 반영이 불가하다

### Documenter
- 산출물과 의사결정이 **재사용 가능**하도록 문서화한다
- “왜 이렇게 했는지”를 남긴다

## Non-Goals
- 조직도/직급/인사 체계를 정의하는 것
- 특정 도구/플랫폼에 Role을 종속시키는 것
