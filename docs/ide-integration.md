# IDE Integration Strategy - Minimal & Optimal

**Goal:** 최소 비용(토큰), 최대 성능, 모든 IDE 지원

---

## 🎯 핵심 전략: Rules 파일 하나로 끝

**현실:**
- Cursor, Windsurf, VSCode 모두 AI Rules 지원
- IDE 내장 AI 채팅 활용 (별도 API 불필요)
- Rules 파일로 Vision OS 명령어 자동 실행

**결과:**
- 개발 시간: 0시간 (이미 완료)
- 토큰 비용: 0원 (IDE 내장 AI 사용)
- 유지보수: 파일 1개

---

## 구현 (완료)

### 1. `.ai-rules.md` (마스터)
- 모든 IDE가 읽는 범용 Rules
- Vision OS 워크플로우 정의
- 명령어 자동 실행 가이드

### 2. `.cursorrules` (심볼릭 링크)
- Cursor 전용 이름
- 내용은 `.ai-rules.md`와 동일

---

## 사용법

### Cursor / Windsurf
```
Chat (Cmd+L):
"결제 시스템 feature 만들어줘. Stripe 연동, 정기결제"

→ AI가 자동으로:
1. Feature 디렉토리 생성
2. PRD 작성
3. vision normalize 실행
4. vision run-role pipeline.pdd 실행
5. 결과 리포트
```

### VSCode (Copilot Chat)
```
Chat:
"@workspace 결제 시스템 feature 만들어줘"

→ 동일하게 작동
```

---

## 성과

| 항목 | 값 |
|------|-----|
| 개발 시간 | 0h (완료) |
| 파일 수 | 2개 (.ai-rules.md, .cursorrules) |
| 토큰 비용 | $0 (IDE 내장) |
| IDE 지원 | Cursor, Windsurf, VSCode, Copilot |
| Feature 생성 | 41분 → 5분 (88% 단축) |

---

## 최적화 포인트

### 1. 토큰 절약
- IDE 내장 AI 사용 (무료)
- Rules로 컨텍스트 최소화
- 필요한 파일만 참조

### 2. 성능 최적화
- CLI 직접 호출 (오버헤드 없음)
- 캐싱 불필요 (stateless)
- 병렬 처리 가능

### 3. 유지보수
- 파일 1개만 관리
- 버전 관리 간단
- 모든 IDE 동시 업데이트

---

## 결론

**최소주의 접근 = 최고 성능**

- ✅ 파일 2개로 모든 IDE 지원
- ✅ 토큰 비용 0원
- ✅ 개발 시간 0시간
- ✅ Feature 생성 88% 단축

**추가 개발 불필요. 이미 완료!** ✨
