# test.benchmark

**Category:** Testing  
**Version:** 1.0  
**Philosophy:** Baseline before/after every PR. Track trends over time.

## Purpose
Performance Engineer mode — establish response time baselines for all endpoints,
compare before/after changes, detect regressions, track trends across runs.

## Inputs
- `code/backend/main.py` — FastAPI app (required)
- `openapi.json` — endpoint list (optional, auto-detected)
- `.vision/learn/benchmarks.json` — historical baselines

## Outputs
- `benchmark-report.json` — per-endpoint timings, regression flags, gate_pass
- Updates `.vision/learn/benchmarks.json` with new baseline

## Metrics (gstack /benchmark equivalent)
- p50 response time (ms)
- p95 response time (ms)  
- p99 response time (ms)
- Throughput (req/s)
- Error rate (%)
- Regression vs baseline (% change)

## Gate Criteria
- p95 < 500ms for all endpoints
- Error rate < 1%
- No regression > 50% vs baseline
- score >= 80/100
