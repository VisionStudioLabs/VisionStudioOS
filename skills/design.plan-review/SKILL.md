# design.plan-review

**Category:** Design  
**Version:** 1.0  
**Philosophy:** Review the plan before a single line of code is written.

## Purpose
7-pass design review of feature.spec.md before pipeline Stage 5.
Catches missing UI states, AI slop risk, and unresolved design decisions
when they are cheap to fix — not after implementation.

## Inputs
- `feature.spec.md` — PRD (required)

## Outputs
- `design.plan-review.json` — scores per pass, gate_pass bool
- Inline additions to `feature.spec.md` for auto-fixable gaps

## 7 Passes (gstack /plan-design-review)
1. **info-arch** — Primary/secondary/tertiary content hierarchy per screen
2. **interaction-states** — All UI states: loading/empty/error/success/disabled
3. **user-journey** — Entry → core action → exit flow completeness
4. **ai-slop** — Gradient hero, 3-col icon grid, uniform radius, Inter-only
5. **design-system** — Token alignment, component reuse, spacing scale
6. **responsive-a11y** — Mobile-first, WCAG 2.2 AA minimum, touch targets
7. **unresolved** — Open design decisions that block implementation

## Gate Criteria
- All 7 passes scored >= 6/10
- No ai-slop patterns in PRD descriptions
- interaction-states coverage >= 80% (features x 5 states)
