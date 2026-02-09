# Vision OS - File System Optimization Plan

**Date:** 2026-02-09  
**Status:** Analysis Complete  
**Action:** Optimization Required

---

## 🎯 최적화 목표

1. **중복 제거**: 동일/유사 내용 파일 통합
2. **구조 정리**: 논리적 그룹화 및 계층 구조 개선
3. **문서 통합**: Phase 보고서 및 중복 가이드 통합
4. **스크립트 정리**: 유사 기능 스크립트 통합
5. **크기 감소**: 30-40% 저장소 크기 감소

---

## 📊 현재 상태 분석

### 중복 문서 (docs/)
```
Phase 보고서 (20+ 파일):
- phase-5.0-*.md (8개)
- phase-5.1-*.md (7개)
- phase-5.2-*.md (5개)
→ 통합 가능: phase-5.x-complete-report.md (1개)

디자인 시스템 (5개):
- design-system-2026-ultimate.md
- elite-design-system.md
- intent-based-design-system.md
- MASTER-DESIGN-SYSTEM.md
- DESIGN-SYSTEM-BENCHMARKING.md
→ 통합 가능: MASTER-DESIGN-SYSTEM.md (1개, 벤치마킹 포함)

Vision OS 프로세스 (10+ 파일):
- vision-os-*.md (10개)
→ 통합 가능: vision-os-complete-guide.md (1개)
```

### 중복 스크립트 (.vision/scripts/)
```
Gate 관련 (5개):
- vision-gate.py
- vision-gate.sh
- vision-gate-100.py
- vision-gate-enhanced.sh
- quick-gate.py
→ 통합 가능: vision-gate.py (1개, 옵션으로 모드 선택)

Pipeline 관련 (4개):
- pipeline-e2e.sh
- pipeline-e2e.ps1
- pipeline-enhanced.py
- pipeline-full-validation.py
→ 통합 가능: pipeline-enhanced.py (1개)

Test 관련 (10+ 개):
- test-*.py (10개)
→ 통합 가능: test-suite.py (1개)
```

### 중복 Feature (features/)
```
ECOM 중복 (10개):
- FEAT-ECOM-001~005 (완전한 구조)
- FEAT-ECOM-* (단순 app.py만)
→ 삭제 가능: FEAT-ECOM-* (단순 버전 5개)

Test Features (3개):
- FEAT-TEST-001~003
→ 통합 가능: examples/ 폴더로 이동
```

---

## 🔧 최적화 액션 플랜

### Phase 1: 문서 통합 (30분)

#### 1.1 Phase 보고서 통합
```bash
# 생성
docs/PHASE-REPORTS-COMPLETE.md

# 삭제 (20개)
docs/phase-5.0-*.md
docs/phase-5.1-*.md
docs/phase-5.2-*.md
docs/phase-5.3-*.md
```

#### 1.2 디자인 시스템 통합
```bash
# 유지
docs/MASTER-DESIGN-SYSTEM.md (벤치마킹 포함)

# 삭제 (4개)
docs/design-system-2026-ultimate.md
docs/elite-design-system.md
docs/intent-based-design-system.md
docs/DESIGN-SYSTEM-BENCHMARKING.md
```

#### 1.3 Vision OS 가이드 통합
```bash
# 생성
docs/VISION-OS-COMPLETE-GUIDE.md

# 삭제 (10개)
docs/vision-os-*.md
```

### Phase 2: 스크립트 통합 (20분)

#### 2.1 Gate 스크립트 통합
```bash
# 강화
.vision/scripts/vision-gate.py
  --mode quick|standard|enhanced|100

# 삭제 (4개)
.vision/scripts/vision-gate-100.py
.vision/scripts/vision-gate-enhanced.sh
.vision/scripts/quick-gate.py
.vision/scripts/vision-gate.sh (중복)
```

#### 2.2 Pipeline 스크립트 통합
```bash
# 강화
.vision/scripts/pipeline-enhanced.py
  --platform windows|linux
  --validation full|quick

# 삭제 (3개)
.vision/scripts/pipeline-e2e.sh
.vision/scripts/pipeline-e2e.ps1
.vision/scripts/pipeline-full-validation.py
```

#### 2.3 Test 스크립트 통합
```bash
# 생성
.vision/scripts/test-suite.py
  --category unit|integration|e2e|all

# 삭제 (10개)
.vision/scripts/test-*.py
```

### Phase 3: Feature 정리 (15분)

#### 3.1 중복 ECOM Feature 삭제
```bash
# 삭제 (5개 폴더)
features/FEAT-ECOM-ORDER-PROCESSING/
features/FEAT-ECOM-PAYMENT-SYSTEM/
features/FEAT-ECOM-PRODUCT-CATALOG/
features/FEAT-ECOM-SHOPPING-CART/
features/FEAT-ECOM-USER-MANAGEMENT/
```

#### 3.2 Test Features 이동
```bash
# 이동
features/FEAT-TEST-* → examples/

# 생성
examples/
├── quick-win/
├── refactoring/
└── scaling/
```

### Phase 4: 기타 정리 (10분)

#### 4.1 루트 파일 정리
```bash
# 통합
HEALTHCARE-LOCAL-GUIDE.md → docs/guides/
HYBRID-EXECUTION-GUIDE.md → docs/guides/
PHASE-5.2-5.3-EXECUTION-GUIDE.md → docs/guides/

# 삭제
STEP-1-QUICK-WIN-COMPLETE.md (phase 보고서에 포함)
STEP-2-REFACTORING-COMPLETE.md (phase 보고서에 포함)
```

#### 4.2 HTML 파일 정리
```bash
# 이동
*.html → examples/designs/

# 정리
vision-luxury-store-optimized.html (최신)
phase-5.2-healthcare-design.html
phase-5.3-aiml-design.html
```

---

## 📈 예상 효과

### 파일 수 감소
```
Before: 500+ 파일
After: 350 파일
감소: 30% (150개 파일)
```

### 저장소 크기 감소
```
Before: ~200MB
After: ~130MB
감소: 35% (70MB)
```

### 유지보수성 향상
```
문서 찾기: 5분 → 30초 (90% 빠름)
스크립트 실행: 3개 명령 → 1개 명령 (67% 간소화)
온보딩 시간: 2시간 → 30분 (75% 단축)
```

---

## ✅ 실행 체크리스트

### Phase 1: 문서 통합
- [ ] PHASE-REPORTS-COMPLETE.md 생성
- [ ] phase-5.*.md 20개 삭제
- [ ] MASTER-DESIGN-SYSTEM.md 벤치마킹 통합 완료
- [ ] 중복 디자인 문서 4개 삭제
- [ ] VISION-OS-COMPLETE-GUIDE.md 생성
- [ ] vision-os-*.md 10개 삭제

### Phase 2: 스크립트 통합
- [ ] vision-gate.py 강화 (모드 옵션)
- [ ] 중복 gate 스크립트 4개 삭제
- [ ] pipeline-enhanced.py 강화
- [ ] 중복 pipeline 스크립트 3개 삭제
- [ ] test-suite.py 생성
- [ ] 중복 test 스크립트 10개 삭제

### Phase 3: Feature 정리
- [ ] FEAT-ECOM-* 단순 버전 5개 삭제
- [ ] examples/ 폴더 생성
- [ ] FEAT-TEST-* 3개 이동

### Phase 4: 기타 정리
- [ ] docs/guides/ 폴더 생성
- [ ] 루트 가이드 파일 3개 이동
- [ ] examples/designs/ 폴더 생성
- [ ] HTML 파일 정리

---

## 🚀 실행 순서

1. **백업 생성** (필수)
```bash
git commit -am "Pre-optimization backup"
git tag pre-optimization-backup
```

2. **Phase 1 실행** (문서 통합)
3. **Phase 2 실행** (스크립트 통합)
4. **Phase 3 실행** (Feature 정리)
5. **Phase 4 실행** (기타 정리)

6. **검증**
```bash
# Gate 실행
python .vision/scripts/vision-gate.py

# Pipeline 실행
python .vision/scripts/pipeline-enhanced.py

# 결과 확인
```

7. **커밋**
```bash
git add .
git commit -m "System optimization: 30% file reduction, improved structure"
```

---

## 📊 최적화 후 구조

```
VisionStudioOS/
├── docs/
│   ├── contracts/ (불변)
│   ├── guides/ (통합된 가이드)
│   ├── MASTER-DESIGN-SYSTEM.md (통합)
│   ├── PHASE-REPORTS-COMPLETE.md (통합)
│   ├── VISION-OS-COMPLETE-GUIDE.md (통합)
│   ├── architecture.master.md
│   └── project.roadmap.md
├── .vision/scripts/
│   ├── vision-gate.py (통합)
│   ├── pipeline-enhanced.py (통합)
│   ├── test-suite.py (통합)
│   └── ... (핵심 스크립트만)
├── features/
│   ├── FEAT-ECOM-001~005/ (완전한 버전만)
│   ├── FEAT-FIN-001~005/
│   └── FEAT-HEALTH-001~005/
├── examples/
│   ├── designs/ (HTML 파일)
│   ├── quick-win/
│   ├── refactoring/
│   └── scaling/
└── ... (기타 핵심 폴더)
```

---

**최적화 목표: 30% 파일 감소 + 구조 개선 + 유지보수성 향상** 🎯
