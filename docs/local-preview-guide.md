# Vision OS Local Preview System

**로컬에서 생성된 시스템을 즉시 확인**

---

## 🎯 기능

### 자동 실행
- Backend API 서버 자동 시작
- Frontend 브라우저 자동 오픈
- 실시간 미리보기

### 통합 환경
- Backend: http://localhost:8000
- Frontend: 브라우저 자동 오픈
- API 문서: http://localhost:8000/docs

---

## 🚀 사용법

### 1. 기본 사용
```bash
# Feature 생성 후 즉시 미리보기
python .vision/scripts/local-preview.py features/FEAT-HEALTH-001-patient-records

# 자동으로:
# - Backend 서버 시작 (port 8000)
# - Frontend 브라우저 오픈
# - 실시간 확인 가능
```

### 2. 파이프라인과 통합
```bash
# 1. 코드 생성
python .vision/scripts/pipeline-full-validation.py features/FEAT-XXX

# 2. 로컬 미리보기
python .vision/scripts/local-preview.py features/FEAT-XXX

# 3. 확인 후 배포
docker-compose up -d
```

---

## 📊 미리보기 화면

```
┌─────────────────────────────────────────────────┐
│ Vision OS Local Preview        [PREVIEW MODE]   │
├─────────────────────────────────────────────────┤
│ Feature: FEAT-HEALTH-001 | Backend: :8000       │
├─────────────────────────────────────────────────┤
│                                                 │
│  [실제 생성된 Frontend 화면]                      │
│                                                 │
│  - 디자인 확인                                    │
│  - 기능 테스트                                    │
│  - API 연동 확인                                  │
│                                                 │
└─────────────────────────────────────────────────┘
```

---

## ✅ 확인 항목

### Frontend
- ✓ 화면 레이아웃
- ✓ 디자인 토큰 적용
- ✓ 컴포넌트 동작
- ✓ API 연동

### Backend
- ✓ API 엔드포인트
- ✓ 인증/인가
- ✓ 데이터 처리
- ✓ 에러 핸들링

### Integration
- ✓ Frontend ↔ Backend 통신
- ✓ 데이터 흐름
- ✓ 사용자 워크플로우

---

## 🎯 장점

**빠른 피드백**
- 생성 즉시 확인
- 수정 사항 즉시 반영
- 배포 전 검증

**완전한 환경**
- 실제 Backend API
- 실제 Frontend UI
- 실제 데이터 흐름

**안전한 테스트**
- 로컬 환경에서만 실행
- 프로덕션 영향 없음
- 자유로운 실험

---

## 📝 워크플로우

```
1. 코드 생성
   ↓
2. 로컬 미리보기 ← 여기서 확인!
   ↓
3. 수정 필요시 재생성
   ↓
4. 만족하면 배포
```

---

## 🔧 고급 사용

### Docker 환경에서 미리보기
```bash
# Docker Compose로 전체 스택 실행
cd features/FEAT-XXX/code/deployment
docker-compose up

# 브라우저에서 확인
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# Database: localhost:5432
```

### 디자인 검증
```bash
# 디자인 토큰 확인
cat features/FEAT-XXX/design.tokens.md

# 실제 적용 확인
python .vision/scripts/local-preview.py features/FEAT-XXX
```

---

**Vision OS → 생성 즉시 확인하는 개발 경험!** 🎆
