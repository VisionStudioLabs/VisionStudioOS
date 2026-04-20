# dev.code-review

**Category:** Development  
**Version:** 1.0  
**Philosophy:** Passing tests do not mean the branch is safe.

## Purpose
Staff Engineer mode — find bugs that pass CI but blow up in production.
Auto-fixes obvious mechanical issues. Flags ambiguous ones for human review.

## Inputs
- `code/backend/main.py` — FastAPI backend (required)
- `code/database/schema.sql` — DB schema (optional)
- `tests/` — test files (optional)

## Outputs
- `code-review-report.json` — findings by severity, gate_pass bool, auto_fixed list

## What It Checks (gstack /review patterns)

### Critical (auto-fix where possible)
- N+1 query patterns (loop + DB call without batch)
- Hardcoded secrets / credentials
- Missing input validation on user-provided data
- SQL injection via string concatenation

### High (flag for human review)
- Race conditions (concurrent write without lock)
- Trust boundary violations (client metadata trusted without validation)
- Missing idempotency on payment/mutation endpoints
- Orphaned resource risk (upload success + processing failure)

### Medium (auto-fix where possible)
- Missing enum handler coverage (if/elif without else)
- Dead code (unreachable branches)
- Missing error handling on external API calls
- Stale comments contradicting code

### Low (informational)
- Completeness gaps (80% solution where 100% costs < 30 min)
- Missing retry logic on transient failures
- Missing rate limiting on sensitive endpoints

## Gate Criteria
- 0 Critical findings
- score >= 80/100
