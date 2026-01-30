# Gate Contract (v1.0)

## Purpose
Vision OS의 Gate는 “품질을 강제하는 최종 판사”이다.
Gate는 통과/실패를 통해 실행의 경계를 물리적으로 고정한다.

## Guarantees (Must)
- Gate 실패 시, 해당 실행 결과는 “완료”로 간주될 수 없다. (stop-the-line)
- Gate는 사람/머신 모두 읽을 수 있는 형태로 결과를 남긴다.
- Gate 결과는 재현 가능해야 하며, 임의/감정/주관에 의존하지 않는다.
- Gate는 최소한 아래 3종 리포트를 생성한다.
  - gate.report.json
  - gate.report.md
  - gate.failures.md

## Gate Minimum Checks (v1)
Gate는 최소 아래를 검사한다.
- Format: 템플릿/필수 섹션/중복 헤딩/문서 구조
- Secrets: 키/토큰/민감정보 유출
- Portability: provider 종속 호출/직접 SDK 호출 감지(예외는 allowlist + rationale)
- Evidence: run 결과/로그/산출물의 존재
- Policy: skill/backend/policy 위반 여부

## Enforcement Rules
- Gate는 “권고”가 아니라 “차단” 권한을 가진다.
- 예외는 반드시 근거(rationale)와 함께 기록되어야 하며, 무기한 예외는 허용하지 않는다.

## Non-Goals
- Gate가 제품 품질의 모든 것을 보장하는 것
- 개발자 경험 최적화(우선은 안전성과 재현성)
