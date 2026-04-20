# design.live-review

**Category:** Design  
**Version:** 1.0  
**Philosophy:** /plan-design-review reviews the plan. /design-review audits the live code.

## Purpose
Designer-who-codes mode — audit generated frontend code for visual quality.
80-item audit on React/CSS files, then fix loop for each finding.
AI Slop score (A-F). One fix per concern, fully traceable.

## Inputs
- `code/frontend/` — React/CSS files (required)
- `DESIGN.md` — design system rules (optional, from design.consultation)
- `design.plan-review.json` — plan review baseline (optional)

## Outputs
- `design-live-review-report.json` — findings, AI slop score, gate_pass
- Auto-fixes applied to CSS files (CSS-only changes are safe)

## 80-Item Audit Categories (gstack /design-review)

### Typography (20 items)
- Heading scale defined (not arbitrary px)
- Body text uses rem (not px)
- Line height set (not default)
- Font-display: swap on @font-face
- Max content width (65ch for prose)

### Color (20 items)  
- No pure black (#000) or pure white (#fff)
- No hardcoded hex in components (use CSS vars)
- Dark mode surface hierarchy
- OKLCH or HSL (not RGB for brand colors)
- Sufficient contrast ratio

### Spacing (15 items)
- 4px grid compliance
- No magic numbers (arbitrary px values)
- Consistent gap/padding tokens

### AI Slop (15 items)
- No gradient backgrounds
- No glassmorphism
- No 3-column icon grids
- No uniform border-radius everywhere
- No inline styles

### Accessibility (10 items)
- focus-visible on all interactive elements
- aria-label on icon buttons
- prefers-reduced-motion respected
- Touch targets >= 44px

## AI Slop Score
- A: 0-1 slop patterns
- B: 2-3 slop patterns
- C: 4-5 slop patterns
- D: 6+ slop patterns

## Gate Criteria
- AI Slop Score >= B
- 0 CRITICAL findings
- score >= 70/100
