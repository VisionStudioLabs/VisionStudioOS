# ops.ship

**Category:** Operations  
**Version:** 1.0  
**Philosophy:** Deploy is not done until canary confirms health.

## Purpose
Release Engineer mode — coverage audit + review gate check + ship readiness.
One command from "approved" to "verified ready to ship."

## Inputs
- `pipeline-report.json` — pipeline results (required)
- `review-readiness.json` — review gate status (optional)
- `regression-report.json` — regression test status (optional)

## Outputs
- `ship-report.json` — gate_pass, coverage, review status, ship verdict

## What It Checks (gstack /ship)

### Coverage Audit
- Current test coverage vs 95% target
- Code path map from pipeline report
- Auto-generates missing tests if coverage < 80%

### Review Gate
- Reads Review Readiness Dashboard (orch.review-readiness)
- Eng Review required (warns if missing, does not block)
- Design Review recommended for UI changes

### Ship Verdict
- READY: all gates pass, coverage >= 95%, 0 critical findings
- WARN: coverage 80-94% or non-critical review gaps
- BLOCKED: coverage < 80% or critical security findings

## Gate Criteria
- pipeline_success = True
- coverage >= 80% (warn below 95%)
- 0 critical security findings
