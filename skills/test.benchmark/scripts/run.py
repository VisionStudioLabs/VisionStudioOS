#!/usr/bin/env python3
"""
test.benchmark -- Performance Engineer mode.
Baseline response times, detect regressions, track trends.
Uses TestClient (in-process) -- no server needed.
"""
import json
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from statistics import mean, median, quantiles

ROOT = Path(__file__).parent.parent.parent.parent
BENCHMARKS_FILE = ROOT / ".vision" / "learn" / "benchmarks.json"
RUNS_PER_ENDPOINT = 10  # enough for p95 with small overhead


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _extract_routes(main_py: Path) -> list:
    """Extract GET routes without path params from main.py."""
    if not main_py.exists():
        return [("GET", "/health")]
    content = main_py.read_text(encoding="utf-8", errors="replace")
    routes = []
    for m in re.finditer(r'@app\.(get|post)\s*\(\s*["\']([^"\']+)["\']', content):
        method = m.group(1).upper()
        path = m.group(2)
        if "{" not in path:
            routes.append((method, path))
    # Prioritize /health and simple GET routes
    routes.sort(key=lambda r: (0 if r[1] == "/health" else 1, r[0] != "GET"))
    return routes[:8] or [("GET", "/health")]


def _benchmark_endpoint(main_py: Path, method: str, path: str, runs: int) -> dict:
    """Measure response time for one endpoint using TestClient subprocess."""
    script = (
        f'import sys, time, json; '
        f'sys.path.insert(0, r"{main_py.parent}"); '
        f'from main import app; '
        f'from fastapi.testclient import TestClient; '
        f'client = TestClient(app); '
        f'client.get("/health");'  # warmup
        f'times = []; errors = 0; '
        f'for _ in range({runs}): '
        f'    t0 = time.perf_counter(); '
        f'    r = client.{method.lower()}("{path}"); '
        f'    ms = (time.perf_counter() - t0) * 1000; '
        f'    times.append(ms); '
        f'    errors += (0 if r.status_code < 500 else 1); '
        f'times.sort(); '
        f'p50 = times[len(times)//2]; '
        f'p95 = times[int(len(times)*0.95)] if len(times) >= 20 else times[-1]; '
        f'p99 = times[-1]; '
        f'print("BENCH:" + json.dumps({{"p50": round(p50,2), "p95": round(p95,2), "p99": round(p99,2), "mean": round(sum(times)/len(times),2), "errors": errors, "runs": {runs}}}))'
    )
    try:
        r = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60
        )
        for line in r.stdout.splitlines():
            if line.startswith("BENCH:"):
                return json.loads(line[6:])
    except Exception as e:
        pass
    return {"p50": 0, "p95": 0, "p99": 0, "mean": 0, "errors": runs, "runs": runs, "error": "benchmark failed"}


def _score_endpoint(metrics: dict, baseline: dict) -> tuple:
    """Score endpoint performance. Returns (score 0-100, regression_pct)."""
    p95 = metrics.get("p95", 0)
    error_rate = metrics.get("errors", 0) / max(metrics.get("runs", 1), 1)

    # Base score from p95
    if p95 < 10:
        score = 100
    elif p95 < 50:
        score = 95
    elif p95 < 100:
        score = 85
    elif p95 < 200:
        score = 75
    elif p95 < 500:
        score = 60
    else:
        score = 30

    # Error rate penalty
    score -= int(error_rate * 100 * 2)

    # Regression vs baseline
    regression_pct = 0.0
    if baseline and baseline.get("p95", 0) > 0:
        prev_p95 = baseline["p95"]
        regression_pct = ((p95 - prev_p95) / prev_p95) * 100
        if regression_pct > 100:
            score -= 30
        elif regression_pct > 50:
            score -= 15
        elif regression_pct > 20:
            score -= 5

    return max(0, min(100, score)), round(regression_pct, 1)


def run(feature_dir: Path) -> dict:
    main_py = feature_dir / "code" / "backend" / "main.py"
    if not main_py.exists():
        result = {
            "gate_pass": True, "score": 100,
            "note": "No backend code found -- skipping benchmark",
            "endpoints": [], "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "benchmark-report.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return result

    routes = _extract_routes(main_py)
    baselines = _load(BENCHMARKS_FILE)
    feature_key = feature_dir.name

    endpoint_results = []
    regressions = []

    for method, path in routes:
        metrics = _benchmark_endpoint(main_py, method, path, RUNS_PER_ENDPOINT)
        baseline = baselines.get(feature_key, {}).get(f"{method}:{path}", {})
        score, regression_pct = _score_endpoint(metrics, baseline)

        entry = {
            "method": method,
            "path": path,
            "p50_ms": metrics.get("p50", 0),
            "p95_ms": metrics.get("p95", 0),
            "p99_ms": metrics.get("p99", 0),
            "mean_ms": metrics.get("mean", 0),
            "error_rate": round(metrics.get("errors", 0) / max(metrics.get("runs", 1), 1) * 100, 1),
            "score": score,
            "regression_pct": regression_pct,
            "baseline_p95": baseline.get("p95", None),
        }
        endpoint_results.append(entry)

        if regression_pct > 50:
            regressions.append(f"{method} {path}: +{regression_pct:.0f}% vs baseline")

    # Overall score
    scores = [e["score"] for e in endpoint_results]
    overall_score = round(sum(scores) / len(scores)) if scores else 100

    # Gate: p95 < 500ms for all, error rate < 1%, no regression > 50%
    gate_pass = (
        all(e["p95_ms"] < 500 or e["p95_ms"] == 0 for e in endpoint_results)
        and all(e["error_rate"] < 1.0 for e in endpoint_results)
        and len(regressions) == 0
        and overall_score >= 80
    )

    # Save new baseline
    if feature_key not in baselines:
        baselines[feature_key] = {}
    for e in endpoint_results:
        key = f"{e['method']}:{e['path']}"
        baselines[feature_key][key] = {
            "p50": e["p50_ms"], "p95": e["p95_ms"], "p99": e["p99_ms"],
            "timestamp": datetime.now().isoformat(),
        }
    BENCHMARKS_FILE.parent.mkdir(parents=True, exist_ok=True)
    BENCHMARKS_FILE.write_text(
        json.dumps(baselines, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    result = {
        "gate_pass":    gate_pass,
        "score":        overall_score,
        "endpoints":    endpoint_results,
        "regressions":  regressions,
        "total_routes": len(routes),
        "timestamp":    datetime.now().isoformat(),
    }
    (feature_dir / "benchmark-report.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return result


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Benchmark: {gate} | Score: {report['score']}/100 | Routes: {report['total_routes']}")

    if report.get("note"):
        print(f"  [INFO] {report['note']}")
        return

    print(f"\n{'Method':<8} {'Path':<30} {'p50':>8} {'p95':>8} {'p99':>8} {'Err%':>6} {'Regr':>8}")
    print("-" * 80)
    for e in report["endpoints"]:
        regr = f"+{e['regression_pct']:.0f}%" if e["regression_pct"] > 5 else (
            f"{e['regression_pct']:.0f}%" if e["regression_pct"] < -5 else "stable"
        )
        print(f"{e['method']:<8} {e['path']:<30} {e['p50_ms']:>7.1f}ms {e['p95_ms']:>7.1f}ms {e['p99_ms']:>7.1f}ms {e['error_rate']:>5.1f}% {regr:>8}")

    if report["regressions"]:
        print(f"\n[REGRESSION]")
        for r in report["regressions"]:
            print(f"  {r}")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
