# orch.investigate

**Category:** Orchestration  
**Version:** 1.0  
**Philosophy:** Iron Law — no fixes without root cause investigation first.

## Purpose
Systematic debugger mode. When something is broken and you don't know why,
trace the data flow, match against known bug patterns, test hypotheses one
at a time. Stop after 3 failed fix attempts and question the architecture.

This prevents the "let me try one more thing" spiral that wastes hours.

## Inputs
- `pipeline-report.json` — failed stages and error output
- `code/backend/main.py` — backend code to trace
- `.vision/learn/knowledge.json` — known bug patterns from history
- `tests/` — test output for error context

## Outputs
- `investigation-report.json` — root cause hypothesis, evidence, fix plan, gate_pass

## Iron Law (gstack /investigate)
1. Read the error. Understand it completely before touching code.
2. Trace the data flow from input to the point of failure.
3. Match against known patterns (knowledge.json).
4. Form ONE hypothesis. Test it.
5. If fix works: document root cause + apply.
6. If fix fails: try next hypothesis (max 3 attempts).
7. After 3 failures: STOP. Question the architecture. Do not thrash.

## Known Bug Pattern Categories
- Import errors (missing deps, wrong path)
- Auth failures (JWT expiry, missing header)
- DB connection (pool exhausted, wrong URL)
- Encoding issues (UTF-8 vs bytes)
- Race conditions (concurrent write without lock)
- Missing route (404 on valid endpoint)
- Schema mismatch (Pydantic validation error)

## Gate Criteria
- Root cause identified (hypothesis confidence >= 60%)
- Fix plan documented
- gate_pass = True when investigation complete (even if fix not yet applied)
