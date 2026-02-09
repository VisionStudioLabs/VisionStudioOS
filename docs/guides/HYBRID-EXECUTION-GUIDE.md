# Phase 5.2/5.3 Hybrid Execution Guide

**현재:** Balanced Mode (수동 실행, 2-3회 승인)  
**목표:** Full-Auto Mode (완전 자동, 0회 승인)

---

## 🎯 Hybrid Execution 4단계 모드

### 1. Safe Mode (초보자용)
```bash
vision auto features/FEAT-HEALTH-002/ --mode safe
```
- **승인:** 4회 (실행 계획, Fixups, 최종 검토, 배포)
- **시간:** 7분
- **자동 수정:** 수동 승인 필요
- **사용 시기:** 처음 사용, 중요한 Feature

### 2. Balanced Mode (기본값) ⭐ 현재 단계
```bash
vision auto features/FEAT-HEALTH-002/ --mode balanced
# 또는
vision auto features/FEAT-HEALTH-002/
```
- **승인:** 2-3회 (실행 계획, Fixups if needed, 최종 검토)
- **시간:** 5분
- **자동 수정:** 자동 적용
- **사용 시기:** 일반적인 Feature 개발

### 3. Turbo Mode (숙련자용)
```bash
vision auto features/FEAT-HEALTH-002/ --mode turbo
```
- **승인:** 0-1회 (최종 검토만)
- **시간:** 3분
- **자동 수정:** 자동 적용
- **사용 시기:** 빠른 프로토타입, 익숙한 Feature

### 4. Full-Auto Mode (CI/CD용) 🎯 최종 목표
```bash
vision auto features/FEAT-HEALTH-002/ --mode full-auto
```
- **승인:** 0회 (완전 자동)
- **시간:** 3분
- **자동 수정:** 자동 적용
- **사용 시기:** CI/CD 파이프라인, 자동화된 배포

---

## 📊 Phase 5.2 Healthcare 실행 계획

### 현재 단계: Balanced Mode로 학습

#### FEAT-HEALTH-002: Appointment Scheduling
```bash
cd features/FEAT-HEALTH-002-appointment-scheduling/
vision auto . --mode balanced

# 예상 승인 포인트:
# 1. 실행 계획 승인 (18 tasks 확인)
# 2. Fixups 승인 (if needed)
# 3. 최종 검토 승인 (9개 산출물 확인)
```

#### FEAT-HEALTH-003: Medical Billing
```bash
cd features/FEAT-HEALTH-003-medical-billing/
vision auto . --mode balanced
```

#### FEAT-HEALTH-004: Prescription Management
```bash
cd features/FEAT-HEALTH-004-prescription-management/
vision auto . --mode balanced
```

#### FEAT-HEALTH-005: HIPAA Compliance
```bash
cd features/FEAT-HEALTH-005-hipaa-compliance/
vision auto . --mode balanced
```

---

## 📊 Phase 5.3 AI/ML Pipeline 실행 계획

### 진화 단계: Turbo Mode로 가속

#### FEAT-ML-001: Data Pipeline
```bash
cd features/FEAT-ML-001-data-pipeline/
vision auto . --mode turbo  # 승인 1회로 감소
```

#### FEAT-ML-002: Model Training
```bash
cd features/FEAT-ML-002-model-training/
vision auto . --mode turbo
```

#### FEAT-ML-003: Model Deployment
```bash
cd features/FEAT-ML-003-model-deployment/
vision auto . --mode turbo
```

#### FEAT-ML-004: A/B Testing
```bash
cd features/FEAT-ML-004-ab-testing/
vision auto . --mode turbo
```

#### FEAT-ML-005: MLOps
```bash
cd features/FEAT-ML-005-mlops/
vision auto . --mode full-auto  # 🎯 완전 자동 테스트
```

---

## 🚀 진화 로드맵

### Phase 5.2 (현재)
```
Balanced Mode → 수동 실행, 2-3회 승인
목적: Vision OS 프로세스 학습 및 검증
```

### Phase 5.3 (다음)
```
Turbo Mode → 빠른 실행, 0-1회 승인
목적: 자동화 신뢰도 향상
```

### Phase 5.4+ (미래)
```
Full-Auto Mode → 완전 자동, 0회 승인
목적: CI/CD 통합, 완전 자동화
```

---

## 📋 실행 체크리스트

### Phase 5.2 Healthcare (Balanced Mode)
- [ ] FEAT-HEALTH-001: ✅ 수동 완료 (예외)
- [ ] FEAT-HEALTH-002: `vision auto . --mode balanced`
- [ ] FEAT-HEALTH-003: `vision auto . --mode balanced`
- [ ] FEAT-HEALTH-004: `vision auto . --mode balanced`
- [ ] FEAT-HEALTH-005: `vision auto . --mode balanced`

### Phase 5.3 AI/ML (Turbo Mode)
- [ ] FEAT-ML-001: `vision auto . --mode turbo`
- [ ] FEAT-ML-002: `vision auto . --mode turbo`
- [ ] FEAT-ML-003: `vision auto . --mode turbo`
- [ ] FEAT-ML-004: `vision auto . --mode turbo`
- [ ] FEAT-ML-005: `vision auto . --mode full-auto` 🎯

---

## 🎯 각 모드별 프로세스 플로우

### Balanced Mode (현재)
```
1. PRD 검증 (자동)
2. Task 생성 (자동)
3. 실행 계획 승인 (수동) ← 승인 1
4. Role 실행 (자동)
5. Gate 검증 (자동)
6. Fixups 승인 (수동, if needed) ← 승인 2
7. 최종 검토 승인 (수동) ← 승인 3
8. Shipped 생성 (자동)
```

### Turbo Mode (다음)
```
1. PRD 검증 (자동)
2. Task 생성 (자동)
3. Role 실행 (자동)
4. Gate 검증 (자동)
5. Fixups 적용 (자동)
6. 최종 검토 승인 (수동) ← 승인 1
7. Shipped 생성 (자동)
```

### Full-Auto Mode (최종)
```
1. PRD 검증 (자동)
2. Task 생성 (자동)
3. Role 실행 (자동)
4. Gate 검증 (자동)
5. Fixups 적용 (자동)
6. Shipped 생성 (자동)
→ 완전 자동, 승인 없음
```

---

## 💡 실행 팁

### 첫 실행 (FEAT-HEALTH-002)
```bash
# Balanced Mode로 프로세스 학습
cd features/FEAT-HEALTH-002-appointment-scheduling/
vision auto . --mode balanced

# 각 승인 포인트에서:
# - 생성된 산출물 확인
# - 품질 지표 확인
# - 프로세스 이해
```

### 익숙해진 후 (FEAT-ML-001~004)
```bash
# Turbo Mode로 가속
vision auto . --mode turbo

# 최종 검토만 수행
```

### 완전 자동화 테스트 (FEAT-ML-005)
```bash
# Full-Auto Mode 테스트
vision auto . --mode full-auto

# 결과만 확인
```

---

## 🎯 성공 기준

### Phase 5.2 완료 기준
- ✅ 5개 Features Balanced Mode 실행
- ✅ 각 Feature 9개 산출물 생성
- ✅ Gate 100% 통과
- ✅ 프로세스 완전 이해

### Phase 5.3 완료 기준
- ✅ 4개 Features Turbo Mode 실행
- ✅ 1개 Feature Full-Auto Mode 실행
- ✅ 자동화 신뢰도 검증
- ✅ CI/CD 준비 완료

---

**다음 단계:** FEAT-HEALTH-002부터 Balanced Mode로 실행 시작! 🚀

```bash
cd features/FEAT-HEALTH-002-appointment-scheduling/
vision auto . --mode balanced
```
