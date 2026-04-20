# PRD Generate Skill

**Version:** v1.0
**Type:** Core Skill
**Risk Level:** Low

## What
자연어 설명을 World-Class 16섹션 PRD(`feature.spec.md`)로 자동 생성하는 스킬.

## Why
- **문제**: `new-feature` 명령이 빈 `{{PLACEHOLDER}}` 템플릿만 생성
- **해결**: 도메인 감지 + `knowledge.json` 패턴 활용으로 즉시 사용 가능한 PRD 생성
- **가치**: AI가 채워야 할 내용을 최소화 → normalize GREEN 90% 달성

## Flow
```
vision new-feature → prd.generate → feature.spec.md (16섹션) → prd.normalize → GREEN
```

## Inputs
- `feature_dir`: feature 디렉토리 경로
- `title`: feature 제목
- `desc`: 자연어 설명 (--desc 플래그)

## Outputs
- `feature.spec.md`: 16섹션 World-Class PRD

## Domain Detection
| Keyword | Domain | Defaults Source |
|---------|--------|-----------------|
| video, stream, HLS, RTMP | video_streaming | knowledge.json patterns |
| payment, stripe, billing | payment | knowledge.json patterns |
| 기타 | default | DOMAIN_DEFAULTS |

## 16 Sections
1. Title
2. Purpose ✅ (normalize 필수)
3. Goals ✅ (normalize 필수)
4. Problem Statement
5. **Competitive Analysis** ✅ (World-Class 추가)
6. Target Users
7. User Stories
8. Requirements ✅ (normalize 필수)
9. Success Criteria ✅ (normalize 필수)
10. Tech Stack
11. **Data Model** ✅ (World-Class 추가)
12. **API Contract** ✅ (World-Class 추가)
13. System Architecture
14. Security & Compliance
15. Performance Targets
16. **Observability** ✅ (World-Class 추가)
17. Risks & Mitigation
18. Business Value & ROI

## Integration
```yaml
prd.generate:
  script: skills/prd.generate/scripts/generate.py
  input: feature_dir, title, desc
  output: feature.spec.md
```
