# Decision Contract (v1.0)

## Purpose
Vision OS에서 “결정(Decision)”을 표준화하여, 어떤 모델/도구가 와도
**결정의 형태는 유지되고 실행과는 분리**되도록 고정한다.

## Guarantees (Must)
- Decision은 반드시 기록된다. (who/why/what/next + timestamp/run_id)
- Decision은 **추천/판단**이며, 실행 권한을 가지지 않는다. (execution: NO)
- Decision은 최소 한 개 이상의 **근거(evidence)** 와 함께 제공되어야 한다.
- Decision 결과는 다음 상태 문서(예: feature.next.md)의 **고정 포맷**으로 출력된다.

## Decision Output (Required)
Decision은 아래 요소를 반드시 포함한다.
- Decision: 선택한 다음 행동 (Next)
- Rationale: 왜 이것이 최선인지
- Risks: 주요 리스크와 완화책
- Dependencies: 선행 조건 / 막힘 요소
- Evidence: 근거 링크/파일/로그
- Execution: NO (v1 고정)

## Non-Goals
- Decision의 정답/정확도 보장
- Decision이 자동으로 실행을 트리거하는 설계
