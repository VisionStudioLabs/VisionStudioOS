# dev.devex-review

**Purpose:** Developer Experience (DX) review — plan stage and live audit.
gstack /plan-devex-review + /devex-review equivalent.

**Two modes:**
- `plan`: Reviews PRD/scaffold for DX quality BEFORE implementation (cheap to fix)
- `live`: Actually tests onboarding flow AFTER implementation (TTHW measurement)

**Inputs:** feature_dir (feature.spec.md + dev.scaffold.md + code/)
**Outputs:** dev.devex-review.json, devex-report.md

**Gate Criteria:** gate_pass = TTHW < 5min AND friction_score < 3

**What it checks (20 dimensions):**

Plan mode:
1. Developer personas defined (who is the target developer?)
2. TTHW (Time To Hello World) target specified
3. Getting started flow documented step by step
4. Error messages are helpful (not "Error: undefined")
5. API naming is consistent and predictable
6. Authentication flow is minimal friction
7. SDK/CLI examples are copy-pasteable
8. Docs have working code examples
9. Competitive TTHW benchmark (vs top 3 competitors)
10. Magical moment defined (the "whoa" for developers)

Live mode:
11. Actually navigates docs and times each step
12. Runs getting started flow end-to-end
13. Measures actual TTHW in seconds
14. Screenshots every friction point
15. Tests error recovery (what happens when you do it wrong?)
16. Checks if API responses are self-documenting
17. Verifies examples actually work (copy-paste test)
18. Compares actual vs planned TTHW (boomerang check)
19. Rates each dimension 0-10 vs plan-devex-review scores
20. Generates friction map with specific fix recommendations

**Used by:** Developer Role, pipeline [REVIEW] stage
**Feeds from:** dev.eng-review (architecture), feature.spec.md (PRD)
