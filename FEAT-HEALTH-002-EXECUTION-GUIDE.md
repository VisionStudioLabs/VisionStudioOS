# Phase 5.2 - FEAT-HEALTH-002 실행 가이드

**Feature:** Appointment Scheduling System  
**Mode:** Balanced (2-3 approvals, 5 minutes)  
**원칙:** AI는 제안만, 실행은 파이프라인

---

## Step 1: PRD 작성 (사용자 실행)

`features/FEAT-HEALTH-002-appointment-scheduling/feature.spec.md` 파일을 다음 내용으로 작성하세요:

```markdown
# Feature Specification: Appointment Scheduling System

**Feature ID:** FEAT-HEALTH-002  
**Priority:** HIGH  
**Complexity:** MEDIUM

---

## 1. Overview

### Purpose
병원 예약 관리 시스템. 실시간 예약, 대기열 관리, 알림 발송.

### Business Value
- 예약 효율성 향상
- 노쇼 감소
- 환자 만족도 향상

---

## 2. Requirements

### Functional Requirements
- FR-1: 실시간 예약 가능 시간 조회
- FR-2: 예약 생성/수정/취소
- FR-3: 대기열 관리
- FR-4: SMS/Email 알림

### Non-Functional Requirements
- NFR-1: 응답 시간 < 200ms
- NFR-2: 동시 예약 충돌 방지
- NFR-3: 99.9% 가용성

---

## 3. Technical Stack

### Backend
- FastAPI 0.104+
- PostgreSQL 15+
- Redis (대기열)
- Celery (알림)

### Frontend
- React 18+
- Calendar UI
- Real-time updates

---

## 4. Design System

### Brand Archetype
- Primary: Caregiver (신뢰, 편안함)
- Secondary: Ruler (효율성, 조직)

### Colors
```css
--primary: #4caf50;
--secondary: #2196f3;
--accent: #ff9800;
```

---

## 5. Success Criteria

- ✅ 예약 생성 < 200ms
- ✅ 충돌 방지 100%
- ✅ 알림 발송 > 99%
```

**작성 완료 후 다음 단계로 진행하세요.**

---

## Step 2: 파이프라인 실행 (사용자 실행)

다음 명령어를 실행하세요:

```bash
cd features/FEAT-HEALTH-002-appointment-scheduling/
vision auto . --mode balanced
```

**예상 프로세스:**
```
🤖 Hybrid Vision OS - Balanced Mode
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

🔍 Validating PRD...
✅ PRD validation passed

📋 Generating tasks...
✅ Generated 18 tasks

📝 Execution Plan
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Feature: FEAT-HEALTH-002-appointment-scheduling
Tasks: 18 items
  1. Database schema design
  2. Real-time availability API
  3. Booking conflict prevention
  4. Notification system
  5. Calendar UI component
  ... and 13 more

Estimated time: 4-5 minutes
Mode: balanced (3 approvals)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Execute plan? [Y/n]: Y  ← 승인 1

🎭 Executing roles...
  → Running planner...
  → Running designer...
  → Running developer...
  → Running tester...
✅ All roles executed successfully

🚪 Running gate verification...
✅ Gate verification passed

✅ Execution Complete
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Generated artifacts: 9
  ✅ feature.tasks.md
  ✅ design.tokens.md
  ✅ design.system.json
  ✅ dev.scaffold.md
  ✅ test.plan.md
  ... and 4 more
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Mark as shipped? [Y/n]: Y  ← 승인 2

📦 Generating shipped evidence...
✅ Shipped evidence: shipped.md

✅ Hybrid execution completed successfully!
```

---

## Step 3: 결과 검증 (사용자 실행)

생성된 산출물을 확인하세요:

```bash
ls -la features/FEAT-HEALTH-002-appointment-scheduling/
```

**예상 산출물 (9개):**
```
✅ feature.spec.md              (PRD)
✅ feature.tasks.md             (18 tasks)
✅ feature.dependencies.json    (Task dependencies)
✅ design.tokens.md             (Design system)
✅ design.system.json           (Structured tokens)
✅ dev.scaffold.md              (Development guide)
✅ dev.structure.json           (Project structure)
✅ test.plan.md                 (Test strategy)
✅ test.cases.json              (Test cases)
✅ shipped.md                   (Completion evidence)
```

**모든 파일이 생성되었다면 ✅ 완료입니다!**

---

## Step 4: 다음 Feature 진행

FEAT-HEALTH-003 (Medical Billing)으로 진행하세요:

```bash
cd ../FEAT-HEALTH-003-medical-billing/
# Step 1부터 반복
```

---

## 🎯 성공 기준

- ✅ 9개 산출물 생성
- ✅ PRD Health > 90%
- ✅ Design Quality > 95%
- ✅ Gate Pass 100%
- ✅ 실행 시간 < 5분

---

## 📊 진행 상황

### Phase 5.2 Healthcare
- [x] FEAT-HEALTH-001: ✅ 완료 (수동)
- [ ] FEAT-HEALTH-002: 🚀 현재 진행
- [ ] FEAT-HEALTH-003: 대기
- [ ] FEAT-HEALTH-004: 대기
- [ ] FEAT-HEALTH-005: 대기

---

**준비되셨나요? Step 1부터 시작하세요!** 🚀
