# orch.review-readiness

**Category:** Orchestration  
**Version:** 1.0  
**Philosophy:** Gate is the final judge. Approver needs evidence, not promises.

## Purpose
Generate Review Readiness Dashboard before Approver signs off.
Reads all review artifacts and produces a single approval-ready summary.

## Inputs
- `feature.prd.report.json` — PRD health
- `design.plan-review.json` — Design plan review
- `pipeline-report.json` — Full pipeline results
- `sprint-contract.json` — Sprint contract (Generator intent)
- `.vision/learn/knowledge.json` — Canary/history

## Outputs
- `review-readiness.json` — gate_pass, all review statuses, verdict

## Dashboard Format (gstack Review Readiness Dashboard)
```
+================================================================+
|                  REVIEW READINESS DASHBOARD                    |
+================================================================+
| Review            | Runs | Last Run         | Status  | Req   |
|-------------------|------|------------------|---------|-------|
| PRD Normalize     |  1   | 2026-07-01 10:00 | CLEAR   | YES   |
| Design Plan Review|  1   | 2026-07-01 10:01 | CLEAR   | YES   |
| Pipeline          |  1   | 2026-07-01 10:05 | CLEAR   | YES   |
| Sprint Contract   |  1   | 2026-07-01 10:05 | CLEAR   | no    |
+----------------------------------------------------------------+
| VERDICT: CLEARED -- All required reviews passed                |
+================================================================+
```

## Gate Criteria
- PRD score >= 80
- Pipeline gate_pass = True
- Design plan review gate_pass = True (if exists)
