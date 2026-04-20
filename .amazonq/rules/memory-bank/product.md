# Vision OS — Product Overview

## What It Is
Vision OS is an AI-first Development Operating System that automates the full software development lifecycle — from PRD to production-ready code — in ~5 minutes per feature. It runs entirely inside the developer's IDE using rules-based AI integration at zero token cost.

## Core Value Proposition
- **5-minute feature generation** (vs 60-120 min manual)
- **15-stage automated pipeline**: PRD → Design → Code → Tests → Security → Ops → CI/CD → Learning
- **$0 IDE integration cost**: Rules files drive AI behavior (no API calls)
- **100% Gate Pass Rate**: Quality is enforced, not suggested
- **Real code output**: FastAPI backend, React frontend, PostgreSQL schema, Docker deployment
- **gstack Sprint Flow**: Think→Plan→Build→Review→Test→Ship→Reflect (18 gstack skills implemented)

## Key Capabilities

### 1. World-Class 15-Stage Pipeline
Stages: PRD normalization → Module extraction → Feature decomposition → Task generation → Design (5-dim scoring) → Component generation → i18n → Code generation + quality loop → Testing + coverage loop → Security scan + autofix → Performance benchmark → DB optimization → OpenAPI docs → Monitoring → Local verification → CI/CD → Learning

### 2. PRD-Driven Development
- `feature.spec.md` is the single source of truth
- PRD health scoring: GREEN (80+) required before pipeline runs
- Auto-improvement loop: up to 5 iterations to reach 100/100
- 9 required sections enforced by `prd.normalize`
- YC-style forcing questions when CORE sections missing

### 3. Dynamic Design System
- 5-dimension scoring: Foundation (20pt) + Historical Trends (15pt) + Latest Trends 2026 (25pt) + Archetype (15pt) + Intent+Benchmark (25pt)
- 185 OSS patterns (shadcn/Radix/MUI/Ant/Tailwind)
- 29 Dribbble trend tags
- 7 locales, RTL support, WCAG 2.2 AAA
- 12 Brand Archetypes
- OKLCH color system, Impeccable design principles

### 4. Gate System (Final Judge)
Gate criteria (v5.9 standard):
- PRD Score = 100/100
- Security Score = 100/100 (OWASP Top 10 + STRIDE)
- DB Score = 100/100
- Monitoring Score = 100/100
- Test Coverage >= 95%
- Performance >= 90/100
- stage13 verified = True

### 5. IDE Integration
- Works in all VSCode-based IDEs (Cursor, Windsurf, VSCode, Copilot)
- `.ai-rules.md` / `.cursorrules` / `.amazonq/rules/` drive AI behavior
- VSCode extension (`extensions/vscode-vision/`) for native commands
- LSP server for `feature.spec.md` real-time validation

### 6. gstack Sprint Skills (18/18 implemented)
- `/office-hours` → planner.yaml forcing_questions
- `/plan-ceo-review` → prd.generate scope modes
- `/plan-eng-review` → dev.eng-review
- `/plan-design-review` → design.plan-review
- `/design-consultation` → design.consultation
- `/review` → dev.code-review (+ adversarial pass)
- `/investigate` → orch.investigate (Iron Law)
- `/design-review` → design.live-review
- `/qa` → test.regression
- `/qa-only` → test.qa-report
- `/ship` → ops.ship + vision ship
- `/canary` → vision canary
- `/benchmark` → test.benchmark
- `/cso` → security-analyzer STRIDE+OWASP
- `/document-release` → docs.release-sync
- `/retro` → vision retro
- `/learn` → vision learn
- `/careful + /freeze + /guard` → ops.guard

## Supported Domains (8)
`ecommerce` · `video_streaming` · `supply_chain` · `social_media` · `gaming` · `smart_city` · `iot` · `payment`

## Target Users
- Solo developers and small teams building production services
- Teams wanting AI-assisted development without per-token API costs
- Projects requiring reproducible, auditable, high-quality code generation

## Current Version
**v5.9 + Phase 6.1** — World-Class Pipeline Complete + gstack Sprint Skills Complete (6.1.35~6.1.54).
