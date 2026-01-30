# Execution Contract (v1.0)

## Purpose
Vision OS에서 “실행(Execution)”이 발생하는 유일한 경로와 안전 경계를 고정한다.
실행은 도구가 아니라 **통제 가능한 사건(event)** 이다.

## Guarantees (Must)
- Execution은 반드시 **(Role → Skill → Backend → Policy → Gate)** 흐름을 따른다.
- 어떤 Role/Agent도 단독으로 “자율 실행(autonomous execution)”할 수 없다. (권한 없는 실행 금지)
- Execution은 항상 **증거(evidence)** 를 남긴다. (inputs/outputs/diff/logs/run_id)
- 네트워크/외부 시스템 접근은 기본 차단이며, 허용은 **명시적 정책 + 근거(rationale)** 가 있어야 한다.

## Constraints
- Execution은 “제안(Proposal)”과 분리된다. 제안은 실행을 유발하지 않는다.
- 파일 시스템 변경은 원칙적으로 **diff/audit 가능**해야 하며, Gate에서 검증 가능한 형태로 남겨야 한다.
- 위험도가 높은 작업은 **sandbox 또는 human 승인 경로**만 허용한다.

## Non-Goals
- 특정 실행 도구(Claude/Cursor/Goose/CI 등) 선택이나 성능 최적화
- 실행 자동화의 수준/범위 확대(이는 Policy/Gate로 단계적으로 확장)
