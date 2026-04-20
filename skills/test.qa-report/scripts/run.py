#!/usr/bin/env python3
"""
test.qa-report -- QA Reporter mode (gstack /qa-only).
Report only. No code changes. Pure evidence of current state.
Health Score (0-100) for human review.
"""
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _extract_routes(main_py: Path) -> list:
    if not main_py.exists():
        return []
    content = main_py.read_text(encoding="utf-8", errors="replace")
    routes = []
    for m in re.finditer(r'@app\.(get|post|put|delete)\s*\(\s*["\']([^"\']+)["\']', content):
        routes.append((m.group(1).upper(), m.group(2)))
    return routes


def _probe_endpoints(main_py: Path, routes: list) -> list:
    """Probe all endpoints via TestClient. Returns list of issue dicts."""
    if not routes:
        return []

    # Build probe script
    probes = []
    for method, path in routes[:15]:
        if "{" in path:
            continue
        if method == "GET":
            probes.append(f'("{method}", "{path}", client.get("{path}"))')
        elif method == "POST":
            probes.append(f'("{method}", "{path}", client.post("{path}", json={{}}))')

    if not probes:
        return []

    script = (
        f'import sys, json; sys.path.insert(0, r"{main_py.parent}"); '
        f'from main import app; from fastapi.testclient import TestClient; '
        f'client = TestClient(app); '
        f'results = []; '
    )
    for probe in probes:
        script += (
            f'try:\n'
            f'    m, p, r = {probe}\n'
            f'    results.append({{"method": m, "path": p, "status": r.status_code, "ok": r.status_code < 400}})\n'
            f'except Exception as e:\n'
            f'    results.append({{"method": m, "path": p, "status": 0, "ok": False, "error": str(e)[:80]}})\n'
        )
    script += 'print("QA_RESULTS:" + json.dumps(results))'

    try:
        r = subprocess.run(
            [sys.executable, "-c", script],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30
        )
        for line in r.stdout.splitlines():
            if line.startswith("QA_RESULTS:"):
                return json.loads(line[11:])
    except Exception:
        pass
    return []


def _classify_issues(results: list) -> list:
    """Classify endpoint results into issues."""
    issues = []
    for r in results:
        status = r.get("status", 0)
        path = r.get("path", "")
        method = r.get("method", "")
        if status == 0:
            issues.append({
                "severity": "CRITICAL",
                "endpoint": f"{method} {path}",
                "status": status,
                "message": f"Server error or import failure: {r.get('error', 'unknown')}",
            })
        elif status >= 500:
            issues.append({
                "severity": "CRITICAL",
                "endpoint": f"{method} {path}",
                "status": status,
                "message": f"HTTP {status} -- server error",
            })
        elif status == 404 and path != "/":
            issues.append({
                "severity": "HIGH",
                "endpoint": f"{method} {path}",
                "status": status,
                "message": f"HTTP 404 -- endpoint not found or not implemented",
            })
        elif status == 401 or status == 403:
            issues.append({
                "severity": "MEDIUM",
                "endpoint": f"{method} {path}",
                "status": status,
                "message": f"HTTP {status} -- auth required (expected for protected endpoints)",
            })
        elif status == 422:
            issues.append({
                "severity": "LOW",
                "endpoint": f"{method} {path}",
                "status": status,
                "message": "HTTP 422 -- validation error (empty body sent, may be expected)",
            })
    return issues


def _health_score(results: list, issues: list) -> int:
    if not results:
        return 0
    ok = sum(1 for r in results if r.get("ok"))
    critical = sum(1 for i in issues if i["severity"] == "CRITICAL")
    high = sum(1 for i in issues if i["severity"] == "HIGH")
    base = round(ok / len(results) * 100)
    score = base - critical * 15 - high * 5
    return max(0, min(100, score))


def run(feature_dir: Path) -> dict:
    main_py = feature_dir / "code" / "backend" / "main.py"
    pipe = _load(feature_dir / "pipeline-report.json")

    if not main_py.exists():
        result = {
            "gate_pass": True,  # report-only, never blocks
            "health_score": 0,
            "note": "No backend code found",
            "issues": [], "endpoints_tested": 0,
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "qa-report.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return result

    routes = _extract_routes(main_py)
    probe_results = _probe_endpoints(main_py, routes)
    issues = _classify_issues(probe_results)
    health = _health_score(probe_results, issues)

    # Also surface known issues from pipeline report
    pipeline_issues = []
    unit_out = pipe.get("results", {}).get("stage7_testing", {}).get("unit", {}).get("output", "") or ""
    for m in re.finditer(r'FAILED\s+(tests/\S+)', unit_out):
        pipeline_issues.append({
            "severity": "HIGH",
            "endpoint": m.group(1),
            "status": "test_failure",
            "message": f"Test failure from last pipeline run: {m.group(1)}",
        })

    all_issues = issues + pipeline_issues

    # A3: QA → eng-review reverse feedback loop
    # gstack: QA results feed back into eng-review failure_modes
    # Real bugs found by QA become known failure modes for next eng review
    eng_review_file = feature_dir / 'dev.eng-review.json'
    if all_issues and eng_review_file.exists():
        try:
            eng_data = json.loads(eng_review_file.read_text(encoding='utf-8', errors='replace'))
            existing_modes = eng_data.get('failure_modes', [])
            # Add new failure modes from QA findings (CRITICAL + HIGH only)
            new_modes = [
                f"QA-FOUND: {i['endpoint']} returned {i['status']} -- {i['message'][:60]}"
                for i in all_issues
                if i['severity'] in ('CRITICAL', 'HIGH')
                and f"QA-FOUND: {i['endpoint']}" not in str(existing_modes)
            ]
            if new_modes:
                eng_data['failure_modes'] = existing_modes + new_modes
                eng_data['qa_feedback_timestamp'] = datetime.now().isoformat()
                eng_review_file.write_text(
                    json.dumps(eng_data, indent=2, ensure_ascii=False), encoding='utf-8'
                )
                print(f'  [QA->ENG] {len(new_modes)} new failure mode(s) added to dev.eng-review.json')
        except Exception:
            pass

    result = {
        "gate_pass":        True,  # report-only, never blocks
        "health_score":     health,
        "health_grade":     "A" if health >= 90 else ("B" if health >= 80 else ("C" if health >= 60 else "D")),
        "endpoints_tested": len(probe_results),
        "endpoints_ok":     sum(1 for r in probe_results if r.get("ok")),
        "issues":           all_issues,
        "by_severity": {
            "CRITICAL": sum(1 for i in all_issues if i["severity"] == "CRITICAL"),
            "HIGH":     sum(1 for i in all_issues if i["severity"] == "HIGH"),
            "MEDIUM":   sum(1 for i in all_issues if i["severity"] == "MEDIUM"),
            "LOW":      sum(1 for i in all_issues if i["severity"] == "LOW"),
        },
        "probe_results":    probe_results,
        "timestamp":        datetime.now().isoformat(),
    }
    (feature_dir / "qa-report.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return result


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    grade = report.get("health_grade", "?")
    score = report.get("health_score", 0)
    tested = report.get("endpoints_tested", 0)
    ok = report.get("endpoints_ok", 0)
    print(f"QA Report: Health Score {score}/100 (Grade {grade}) | {ok}/{tested} endpoints OK")

    if report.get("note"):
        print(f"  [INFO] {report['note']}")
        return

    by_sev = report.get("by_severity", {})
    for sev in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
        count = by_sev.get(sev, 0)
        if count:
            print(f"  {sev:<10} {count}")

    for issue in report.get("issues", [])[:10]:
        print(f"  [{issue['severity']}] {issue['endpoint']}: {issue['message'][:70]}")

    print(f"\n  [NOTE] Report only -- no code changes made")
    sys.exit(0)  # always exit 0 -- report-only never blocks


if __name__ == "__main__":
    main()
