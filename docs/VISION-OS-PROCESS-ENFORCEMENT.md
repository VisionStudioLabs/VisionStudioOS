# Vision OS 프로세스 강제 실행 가이드

**문제:** Phase 5.2/5.3에서 Vision OS 프로세스가 실행되지 않음  
**원인:** 자동화 파이프라인 미실행, 수동 코드 작성  
**해결:** Vision OS 표준 프로세스 강제 실행

---

## 🚨 근본 원인 분석

### 1. 자동화 스크립트 미실행
```bash
# 실행했어야 할 명령어:
vision auto features/FEAT-HEALTH-001/
# 또는
bash .vision/scripts/pipeline-e2e.sh
```

### 2. 프로세스 플로우 누락
- ❌ vision normalize 미실행
- ❌ pipeline.pdd 미실행
- ❌ 9개 산출물 자동 생성 안됨
- ❌ Gate 검증 미실행

### 3. Vision OS 원칙 위반
- **원칙:** AI는 제안만, 실행은 파이프라인
- **실제:** AI가 직접 코드 작성 (우회)

---

## ✅ 올바른 Vision OS 프로세스

### Step 1: PRD 작성
```bash
cd features/FEAT-HEALTH-001/
# feature.spec.md 작성
```

### Step 2: PRD Normalization
```bash
export VISION_FEATURE_DIR="$(pwd)"
python .vision/skills/prd.normalize/scripts/normalize.py
```

**출력:**
- feature.prd.report.json
- PRD Health: GREEN/YELLOW/RED

### Step 3: Pipeline 실행
```bash
bash .vision/scripts/pipeline-e2e.sh
```

**자동 생성되는 9개 산출물:**
1. feature.tasks.md
2. feature.dependencies.json
3. design.tokens.md
4. design.system.json
5. dev.scaffold.md
6. dev.structure.json
7. test.plan.md
8. test.cases.json
9. feature.fixups.md (if needed)

### Step 4: Gate 검증
```bash
bash .vision/scripts/vision-gate.sh
```

**검증 항목:**
- PRD Health > 90%
- Design Quality > 95%
- Security Score > 98%
- Test Coverage 100%

### Step 5: Approval
```bash
python .vision/scripts/approval-manager.py approve
```

### Step 6: Deployment
```bash
docker-compose up -d
kubectl apply -f kubernetes.yaml
```

---

## 🔧 Phase 5.2/5.3 재실행 계획

### FEAT-HEALTH-001 (Patient Records)
```bash
cd features/FEAT-HEALTH-001-patient-records/

# 1. PRD 검증
export VISION_FEATURE_DIR="$(pwd)"
python ../../.vision/skills/prd.normalize/scripts/normalize.py

# 2. Pipeline 실행
bash ../../.vision/scripts/pipeline-e2e.sh

# 3. Gate 검증
bash ../../.vision/scripts/vision-gate.sh

# 4. Approval
python ../../.vision/scripts/approval-manager.py approve

# 5. Deployment
docker-compose up -d
```

### FEAT-HEALTH-002~005 (동일 프로세스)
```bash
for feat in FEAT-HEALTH-002 FEAT-HEALTH-003 FEAT-HEALTH-004 FEAT-HEALTH-005; do
    cd features/$feat/
    export VISION_FEATURE_DIR="$(pwd)"
    bash ../../.vision/scripts/pipeline-e2e.sh
    bash ../../.vision/scripts/vision-gate.sh
done
```

### FEAT-ML-001~005 (AI/ML Pipeline)
```bash
for feat in FEAT-ML-001 FEAT-ML-002 FEAT-ML-003 FEAT-ML-004 FEAT-ML-005; do
    cd features/$feat/
    export VISION_FEATURE_DIR="$(pwd)"
    bash ../../.vision/scripts/pipeline-e2e.sh
    bash ../../.vision/scripts/vision-gate.sh
done
```

---

## 📊 검증 체크리스트

### Phase 5.2 Healthcare (5 features)
- [ ] FEAT-HEALTH-001: Pipeline 실행 ✅
- [ ] FEAT-HEALTH-002: Pipeline 실행
- [ ] FEAT-HEALTH-003: Pipeline 실행
- [ ] FEAT-HEALTH-004: Pipeline 실행
- [ ] FEAT-HEALTH-005: Pipeline 실행

### Phase 5.3 AI/ML (5 features)
- [ ] FEAT-ML-001: Pipeline 실행
- [ ] FEAT-ML-002: Pipeline 실행
- [ ] FEAT-ML-003: Pipeline 실행
- [ ] FEAT-ML-004: Pipeline 실행
- [ ] FEAT-ML-005: Pipeline 실행

---

## 🎯 Vision OS 프로세스 강제 규칙

### 규칙 1: 파이프라인 필수 실행
- ❌ AI가 직접 코드 작성
- ✅ pipeline-e2e.sh 실행

### 규칙 2: 9개 산출물 필수
- feature.tasks.md
- design.tokens.md
- design.system.json
- dev.scaffold.md
- dev.structure.json
- test.plan.md
- test.cases.json
- feature.dependencies.json
- feature.prd.report.json

### 규칙 3: Gate 검증 필수
- PRD Health > 90%
- Design Quality > 95%
- Security Score > 98%

### 규칙 4: Approval 필수
- feature.approval.md 생성
- Approver 서명 필수

---

## 🚀 다음 단계

1. **FEAT-HEALTH-001 검증 완료** ✅
2. **FEAT-HEALTH-002~005 Pipeline 실행** (다음)
3. **FEAT-ML-001~005 Pipeline 실행** (다음)
4. **Phase 5.2/5.3 완전 검증** (최종)

---

**Vision OS 프로세스 강제 실행:** 필수  
**자동화 파이프라인:** 반드시 사용  
**AI 직접 코드 작성:** 금지
