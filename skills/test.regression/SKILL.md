# test.regression

**Category:** Testing  
**Version:** 1.0  
**Philosophy:** Every bug fix must generate a regression test that catches the exact scenario.

## Purpose
When a bug is fixed and verified, automatically generate a regression test
that catches the exact scenario that broke. Tests include full attribution
tracing back to the pipeline report.

## Inputs
- `pipeline-report.json` — failed tests from last run (required)
- `code/backend/main.py` — to extract actual routes
- `tests/` — existing test files

## Outputs
- `tests/test_regression.py` — regression tests for all fixed bugs
- `regression-report.json` — gate_pass, tests_generated count

## Gate Criteria
- All previously failing tests now have regression coverage
- gate_pass = True when regression file generated successfully
