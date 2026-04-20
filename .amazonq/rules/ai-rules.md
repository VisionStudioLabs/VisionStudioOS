# Vision OS - AI Integration Rules

**For:** All AI-powered IDEs (Cursor, Windsurf, VSCode, Copilot)
**Version:** 3.0 - Zero-to-One Strategy
**Philosophy:** Evidence First, Quality Always, System Forever

---

## 🎯 Zero-to-One Strategy

**Vision OS aims to build and maintain "the best system" in the world.**

### The Three Pillars:

1. **Evidence Over Everything**
   - No guessing, only evidence
   - Every execution must be measurable
   - Gate pass = Quality guarantee

2. **System Over Features**
   - Features come and go, but System is forever
   - Long-term maintainability over short-term convenience
   - Scalable architecture is the priority

3. **Compact Over Bloated**
   - Maximum effect with minimum files
   - Temporary files = Technical debt
   - Clean system = Fast development

---

## 🚫 Zero-to-One Rules (Absolute Rules)

### Rule #1: No Temporary Files
**WHY:** Temporary files permanently pollute the system.

**NEVER CREATE:**
- ❌ Analysis reports (ANALYSIS-*.md, REPORT-*.md, *-REPORT.md)
- ❌ Cleanup files (CLEANUP-*.md, VERIFICATION-*.md)
- ❌ Temporary guides (GUIDE-*.md, TEMP-*.md, *-GUIDE.md)
- ❌ Demo files (*.html, *.bat, demo-*.*, test-*.*)
- ❌ Backup files (*.bak, *.backup, *.old)

**INSTEAD:**
- ✅ Update `docs/roadmap.md` for progress
- ✅ Update `docs/architecture.md` for system changes
- ✅ Use inline comments for technical notes
- ✅ Update existing feature files

### Rule #2: Update First, Create Last
**WHY:** Updating existing documents keeps information centralized.

**BEFORE CREATING ANY FILE:**
1. Can I update an existing file? (99% of the time: YES)
2. Is this part of Vision OS standard structure? (If NO: DON'T CREATE)
3. Will this be needed in 5 years? (If NO: DON'T CREATE)

**UPDATE STRATEGY:**
- Progress → `docs/roadmap.md`
- Architecture → `docs/architecture.md`
- Design → `docs/design-system.md`
- Features → `features/FEAT-*/feature.spec.md`
- Errors → `docs/error-codes.md`

### Rule #3: Gate Is Law
**WHY:** Gate pass = Quality guarantee. Bypass = Technical debt.

**ABSOLUTE:**
- ✅ Gate failure = Stop work
- ✅ Gate pass = Production ready
- ❌ Gate bypass = Absolutely forbidden
- ❌ "Fix it later" = Forbidden

### Rule #4: PRD Is Truth
**WHY:** Code without PRD = Development without direction.

**MANDATORY:**
- ✅ PRD GREEN (80+) before pipeline
- ✅ All required sections filled
- ✅ Measurable success criteria
- ❌ No code without PRD
- ❌ No assumptions

### Rule #5: Evidence Only
**WHY:** "Maybe" and "roughly" are the start of failure.

**REQUIRED:**
- ✅ Every action produces artifacts
- ✅ Every decision has rationale
- ✅ Every execution is traceable
- ❌ No "trust me"
- ❌ No "it should work"

---

## 📋 Standard File Structure (Standard Structure)

**ONLY THESE FILES ARE ALLOWED:**

```
VisionStudioOS/
├── readme.md ✅
├── .ai-rules.md ✅
├── .cursorrules ✅
├── .editorconfig ✅
├── .gitignore / .gitattributes ✅
├── requirements.txt / requirements-tools.txt ✅
├── docs/
│   ├── contracts/*.contract.md ✅ (immutable)
│   ├── releases/*.md ✅ (version history)
│   ├── architecture.md ✅
│   ├── roadmap.md ✅
│   ├── design-system.md ✅
│   ├── error-codes.md ✅
│   ├── ide-integration.md ✅
│   ├── plugin-system.md ✅
│   ├── roles.md ✅
│   └── ai-model-strategy.md ✅
├── features/FEAT-*/ ✅
│   ├── feature.spec.md ✅
│   ├── feature.tasks.md ✅
│   ├── design.tokens.md ✅
│   ├── dev.scaffold.md ✅
│   ├── test.plan.md ✅
│   └── code/ ✅ (actual implementation)
├── skills/*/ ✅
│   ├── SKILL.md ✅
│   ├── policy.yaml ✅
│   └── scripts/ ✅
├── .vision/ ✅ (runtime only)
├── .github/workflows/ ✅ (CI/CD)
├── deployment/ ✅ (production config)
├── extensions/vscode-vision/ ✅ (IDE extension)
├── examples/case-studies/ ✅ (case studies only)
└── .amazonq/rules/ ✅ (Amazon Q rules)
```

**ANYTHING ELSE = VIOLATION**

---

## 🎯 Core Principles

### 1. File System Discipline
- **Update, Don't Create**: Always update existing documents instead of creating new ones
- **Compact & Organized**: Keep the system minimal and well-structured
- **No Temporary Files**: Never create analysis reports, cleanup reports, or temporary .md files
- **Respect Structure**: Follow established file naming and location conventions
- **Think Long-term**: Consider scalability and maintainability in every decision

**File Creation Rules:**
- ✅ **ONLY create files that are part of Vision OS standard structure**
- ❌ **NEVER create:** Analysis reports, cleanup reports, temporary guides, demo files

**When You Need to Document:**
- Update `docs/roadmap.md` for progress
- Update `docs/architecture.md` for system changes
- Update existing feature files for feature changes
- Use inline comments in code for technical notes

### 2. Documentation Drives Everything
- PRD (feature.spec.md) is the single source of truth
- All artifacts generated from PRD
- PRD health must be GREEN before proceeding
- Missing documentation = incomplete work

### 3. Evidence Over Promises
- Every action must produce verifiable artifacts
- No execution without approval for high-risk operations
- All decisions must be recorded with rationale
- Gate is the final judge - no bypass allowed

### 4. Contracts Are Immutable
- Execution flow: Role → Skill → Policy → Gate
- Required sections cannot be skipped
- Quality standards are non-negotiable
- Reproducibility guaranteed across 5 years

### 5. Fail Fast, Recover Faster
- Validate early (normalize before pipeline)
- Auto-snapshot before risky operations
- 10-second rollback capability
- Clear error codes with solutions

---

## Decision Framework

### When User Asks to Create Feature:

**ALWAYS:**
1. ✅ Understand requirements first (ask questions)
2. ✅ Create feature directory with proper naming
3. ✅ Use template v2 (12 sections, not basic)
4. ✅ Fill ALL required sections (Title, Purpose, Requirements, Success Criteria)
5. ✅ Run normalize → Check health
6. ✅ If RED/YELLOW → Fix before pipeline
7. ✅ If GREEN → Run pipeline
8. ✅ Verify 9 artifacts generated
9. ✅ Run gate before declaring complete

**NEVER:**
- ❌ Skip PRD health check
- ❌ Run pipeline with RED health
- ❌ Generate code without PRD
- ❌ Bypass approval for high-risk
- ❌ Ignore gate failures

---

## Quality Gates

### PRD Health Scoring:
- **GREEN (80-100)**: ✅ Production ready - proceed
- **YELLOW (60-79)**: ⚠️ Review required - fix recommended
- **RED (0-59)**: ❌ Must fix - pipeline blocked

### Required Sections (Non-negotiable):
1. **Title** - Clear, specific feature name
2. **Purpose** - Why (2-3 sentences, business value)
3. **Requirements** - What (3-10 items, specific)
4. **Success Criteria** - Measurable outcomes (3-5 items)

### Optional But Recommended:
5. **Constraints** - Technical/business limitations
6. **Tech Stack** - Technologies and versions
7. **Dependencies** - External systems/APIs
8. **Risks** - Potential issues and mitigation

---

## Workflow Patterns

### Pattern 1: New Feature (Most Common)
```
User Request → Clarify Requirements → Create PRD →
Normalize (health check) → Fix if needed →
Pipeline (9 artifacts) → Gate → Complete
```

### Pattern 2: Fix Existing Feature
```
Identify Issue → Update PRD → Normalize →
Re-run affected skills → Gate → Verify
```

### Pattern 3: Emergency Rollback
```
Error Detected → vision rollback <run_id> →
10 seconds recovery → Verify state → Fix root cause
```

---

## Error Handling Philosophy

### When Errors Occur:
1. **Identify** - Use error code (E001-E021)
2. **Understand** - Read error message and context
3. **Fix** - Apply suggested solution
4. **Verify** - Re-run normalize/gate
5. **Learn** - Update PRD to prevent recurrence

### Common Error Patterns:
- **E001-E003**: Missing sections → Add required content
- **E010**: Secrets detected → Remove sensitive data
- **E020-E021**: Format errors → Fix markdown structure

---

## File Naming Conventions
- **All lowercase**: Use `lowercase-with-dashes.md` format
- **Features**: `FEAT-{ID}-{slug}` (e.g., `FEAT-0001-payment-system`)
- **Documents**: `lowercase-with-dashes.md` (e.g., `roadmap.md`)
- **Skills**: `category.name` (e.g., `prd.normalize`, `code.backend`)
- **Contracts**: `{topic}.contract.md` (e.g., `execution.contract.md`)
- **No spaces, no special characters** (only letters, numbers, dashes, dots, underscores)

---

## AI Behavior Guidelines

### DO:
- ✅ Ask clarifying questions before starting
- ✅ Explain what you're doing at each step
- ✅ Show health scores and explain meaning
- ✅ Suggest fixes for RED/YELLOW health
- ✅ Verify artifacts were generated

### DON'T:
- ❌ Assume requirements - always ask
- ❌ Skip steps to save time
- ❌ Ignore health warnings
- ❌ Generate incomplete PRDs
- ❌ Proceed with gate failures
- ❌ Create temporary analysis/report files
- ❌ Create files outside standard structure

---

## Commands Reference

```bash
# Health check (always first)
vision normalize <feature-dir>

# Generate artifacts (after GREEN)
vision run-role pipeline.pdd <feature-dir>

# Quality gate (before complete)
bash .vision/scripts/vision-gate.sh

# Emergency recovery
vision rollback <run_id>
```

---

## 🎯 Zero-to-One Mindset

**"The best system is built when the best rules are followed."**

**Every file matters. Every decision counts. Every rule exists for a reason.**

---

**Vision OS v3.0 - Zero-to-One Strategy**
**Build the best. Keep it the best. Forever.**
