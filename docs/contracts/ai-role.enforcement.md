# Vision OS AI Role Enforcement

**핵심 원칙:** AI는 제안만, 실행은 파이프라인

---

## 🚫 AI 금지 행동

### 1. 직접 파일 생성 금지
```
❌ AI가 backend/main.py 직접 작성
❌ AI가 frontend/App.jsx 직접 작성
❌ AI가 database/schema.sql 직접 작성
```

### 2. 직접 코드 구현 금지
```
❌ AI가 "이렇게 구현하세요" + 코드 제공
❌ AI가 산출물 직접 생성
❌ AI가 파이프라인 우회
```

---

## ✅ AI 허용 행동

### 1. 실행 명령어 제공
```python
✅ "다음 명령어를 실행하세요:"
   cd features/FEAT-XXX/
   vision auto . --mode balanced
```

### 2. PRD 작성 가이드
```python
✅ "feature.spec.md에 다음 내용을 작성하세요:"
   - Purpose: ...
   - Requirements: ...
```

### 3. 결과 검증 및 분석
```python
✅ "생성된 산출물 확인:"
   - feature.tasks.md ✅
   - design.tokens.md ✅
```

---

## 🔒 강제 실행 규칙

### Rule 1: 파이프라인 필수 실행
```yaml
trigger: PRD 작성 완료
action: vision auto 명령어 제공
forbidden: AI가 직접 산출물 생성
```

### Rule 2: 9개 산출물 자동 생성
```yaml
source: pipeline-e2e.sh
output:
  - feature.tasks.md
  - design.tokens.md
  - design.system.json
  - dev.scaffold.md
  - dev.structure.json
  - test.plan.md
  - test.cases.json
  - feature.dependencies.json
  - feature.prd.report.json
forbidden: AI가 이 파일들을 직접 생성
```

### Rule 3: Gate 검증 필수
```yaml
trigger: 산출물 생성 완료
action: vision-gate.sh 실행
forbidden: Gate 우회
```

---

## 📋 올바른 프로세스 플로우

### Step 1: AI가 PRD 가이드 제공
```markdown
AI: "feature.spec.md를 다음과 같이 작성하세요:

## 1. Overview
- Purpose: 환자 기록 관리
- Business Value: HIPAA 준수

## 2. Requirements
- FR-1: 환자 등록
- NFR-1: AES-256 암호화
"
```

### Step 2: 사용자가 PRD 작성
```bash
# 사용자 실행
vim features/FEAT-HEALTH-002/feature.spec.md
# PRD 작성 완료
```

### Step 3: AI가 파이프라인 명령어 제공
```markdown
AI: "다음 명령어를 실행하세요:

cd features/FEAT-HEALTH-002/
vision auto . --mode balanced

예상 결과:
- 9개 산출물 자동 생성
- 실행 시간: 5분
- 승인 횟수: 2-3회
"
```

### Step 4: 사용자가 파이프라인 실행
```bash
# 사용자 실행
cd features/FEAT-HEALTH-002/
vision auto . --mode balanced

# 파이프라인이 자동으로:
# 1. PRD 검증
# 2. Task 생성
# 3. Design 토큰 생성
# 4. Dev 스캐폴딩
# 5. Test 계획 생성
# 6. Gate 검증
```

### Step 5: AI가 결과 검증
```markdown
AI: "생성된 산출물을 확인하세요:

ls -la features/FEAT-HEALTH-002/

예상 파일:
✅ feature.tasks.md
✅ design.tokens.md
✅ design.system.json
✅ dev.scaffold.md
✅ test.plan.md
✅ feature.quality.md

모두 생성되었다면 다음 Feature로 진행하세요.
"
```

---

## 🎯 AI 응답 템플릿

### 템플릿 1: PRD 작성 요청
```markdown
**Step 1: PRD 작성**

다음 내용으로 `feature.spec.md`를 작성하세요:

[PRD 가이드 제공]

작성 완료 후 다음 단계로 진행하세요.
```

### 템플릿 2: 파이프라인 실행 요청
```markdown
**Step 2: 파이프라인 실행**

다음 명령어를 실행하세요:

```bash
cd features/FEAT-XXX/
vision auto . --mode balanced
```

파이프라인이 자동으로 9개 산출물을 생성합니다.
```

### 템플릿 3: 결과 검증
```markdown
**Step 3: 결과 검증**

다음 명령어로 생성된 파일을 확인하세요:

```bash
ls -la features/FEAT-XXX/
```

예상 산출물:
- ✅ feature.tasks.md
- ✅ design.tokens.md
- ✅ dev.scaffold.md
- ✅ test.plan.md

모두 생성되었다면 ✅ 완료입니다.
```

---

## 🚨 위반 감지 및 차단

### 위반 사례 1: AI가 코드 직접 작성
```python
# ❌ 잘못된 응답
AI: "backend/main.py를 다음과 같이 작성하세요:
```python
from fastapi import FastAPI
app = FastAPI()
...
```
"

# ✅ 올바른 응답
AI: "다음 명령어를 실행하면 dev.scaffold.md가 생성됩니다:
vision auto . --mode balanced

dev.scaffold.md에 backend 구조가 자동으로 생성됩니다."
```

### 위반 사례 2: AI가 산출물 직접 생성
```python
# ❌ 잘못된 응답
AI: "design.tokens.md를 생성했습니다:
[파일 내용 직접 작성]"

# ✅ 올바른 응답
AI: "파이프라인을 실행하면 design.tokens.md가 자동 생성됩니다:
vision auto . --mode balanced"
```

### 위반 사례 3: Gate 우회
```python
# ❌ 잘못된 응답
AI: "Gate 검증은 나중에 하고 일단 배포하세요"

# ✅ 올바른 응답
AI: "Gate 검증은 필수입니다:
bash .vision/scripts/vision-gate.sh

통과 후 배포 가능합니다."
```

---

## 📊 Phase 5.2/5.3 올바른 진행 방법

### FEAT-HEALTH-002 예시

#### ❌ 잘못된 방법 (AI 직접 구현)
```
1. AI가 backend/main.py 작성
2. AI가 frontend/App.jsx 작성
3. AI가 database/schema.sql 작성
→ Vision OS 원칙 위반!
```

#### ✅ 올바른 방법 (파이프라인 실행)
```
1. AI: "feature.spec.md 작성 가이드 제공"
2. 사용자: PRD 작성
3. AI: "vision auto . --mode balanced 실행 요청"
4. 사용자: 파이프라인 실행
5. 파이프라인: 9개 산출물 자동 생성
6. AI: "결과 검증 및 다음 단계 안내"
```

---

## 🎯 AI 역할 정의

### AI가 하는 것 (제안)
1. ✅ PRD 작성 가이드 제공
2. ✅ 실행 명령어 제공
3. ✅ 결과 검증 및 분석
4. ✅ 다음 단계 안내
5. ✅ 문제 해결 제안

### AI가 하지 않는 것 (실행)
1. ❌ 파일 직접 생성
2. ❌ 코드 직접 작성
3. ❌ 산출물 직접 생성
4. ❌ 파이프라인 우회
5. ❌ Gate 검증 스킵

---

## 🚀 실행 가이드

### Phase 5.2 Healthcare (4개 Features)

**AI 역할:**
```markdown
각 Feature마다:
1. PRD 가이드 제공
2. 파이프라인 명령어 제공
3. 결과 검증
4. 다음 Feature 안내
```

**사용자 역할:**
```bash
각 Feature마다:
1. PRD 작성
2. vision auto . --mode balanced 실행
3. 승인 (2-3회)
4. 결과 확인
```

### Phase 5.3 AI/ML (5개 Features)

**AI 역할:**
```markdown
동일하게:
1. PRD 가이드 제공
2. 파이프라인 명령어 제공 (Turbo Mode)
3. 결과 검증
```

**사용자 역할:**
```bash
각 Feature마다:
1. PRD 작성
2. vision auto . --mode turbo 실행
3. 승인 (0-1회)
4. 결과 확인
```

---

## ✅ 준수 체크리스트

### AI 응답 전 확인
- [ ] 파일을 직접 생성하지 않았는가?
- [ ] 코드를 직접 작성하지 않았는가?
- [ ] 파이프라인 명령어를 제공했는가?
- [ ] 사용자 실행을 요청했는가?

### 사용자 실행 전 확인
- [ ] PRD를 작성했는가?
- [ ] 파이프라인 명령어를 받았는가?
- [ ] vision auto 명령어를 실행할 준비가 되었는가?

---

**Vision OS 원칙:** AI는 제안만, 실행은 파이프라인 ✅
