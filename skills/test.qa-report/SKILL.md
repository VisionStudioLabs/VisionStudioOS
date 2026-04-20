# test.qa-report

**Category:** Testing  
**Version:** 1.0  
**Philosophy:** Report only. No code changes. Pure evidence of current state.

## Purpose
QA Reporter mode — same methodology as test.regression but report only.
Use when you want a pure bug report without code changes.
Documents current state for human review before deciding what to fix.

## Inputs
- `code/backend/main.py` — FastAPI app (required)
- `tests/` — existing test files (optional)
- `pipeline-report.json` — previous run results (optional)

## Outputs
- `qa-report.json` — Health Score, issues by severity, no code changes

## Health Score (0-100)
- 100: All endpoints respond 200/201, 0 errors
- 80-99: Minor issues (some 404s, non-critical)
- 60-79: Moderate issues (auth failures, missing endpoints)
- <60: Critical issues (server errors, import failures)

## Gate Criteria
- gate_pass = True always (report-only, never blocks)
- Health Score surfaced for human decision
