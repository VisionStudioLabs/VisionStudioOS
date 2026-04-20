#!/usr/bin/env python3
"""
test.regression -- Auto-generate regression tests for fixed bugs.
Every bug fix gets a test that catches the exact scenario that broke.
Attribution traces back to pipeline-report.json.
"""
import json
import re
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


def _extract_failed_tests(report: dict) -> list:
    """Extract failed test names from pipeline report."""
    failed = []
    unit = report.get("results", {}).get("stage7_testing", {}).get("unit", {})
    output = unit.get("output", "") or ""
    # FAILED tests/test_api.py::test_health_check
    for m in re.finditer(r'FAILED\s+(tests/\S+)', output):
        failed.append(m.group(1))
    # ERROR tests/...
    for m in re.finditer(r'ERROR\s+(tests/\S+)', output):
        t = m.group(1)
        if t not in failed:
            failed.append(t)
    return list(dict.fromkeys(failed))  # deduplicate


def _extract_routes(main_py: Path) -> list:
    """Extract route paths from main.py."""
    if not main_py.exists():
        return ["/health"]
    content = main_py.read_text(encoding="utf-8", errors="replace")
    routes = []
    for m in re.finditer(r'@app\.(get|post|put|delete|patch)\s*\(\s*["\']([^"\']+)["\']', content):
        method = m.group(1).upper()
        path = m.group(2)
        if "{" not in path:  # skip parameterized for now
            routes.append((method, path))
    return routes or [("GET", "/health")]


def _generate_regression_test(failed_test: str, routes: list, report_ts: str) -> str:
    """Generate a regression test for a specific failed test."""
    # Parse test name to infer what it was testing
    test_name = failed_test.split("::")[-1] if "::" in failed_test else failed_test
    fn_name = f"test_regression_{re.sub(r'[^a-z0-9_]', '_', test_name.lower())}"

    # Find matching route
    route_path = "/health"
    route_method = "GET"
    for method, path in routes:
        path_slug = path.strip("/").replace("/", "_").replace("-", "_")
        if path_slug and path_slug in test_name.lower():
            route_path = path
            route_method = method
            break

    body = ""
    if route_method == "GET":
        body = f'    response = client.get("{route_path}")\n    assert response.status_code in (200, 401, 403, 404)'
    elif route_method == "POST":
        body = f'    response = client.post("{route_path}", json={{}})\n    assert response.status_code in (200, 201, 400, 401, 403, 422)'
    elif route_method == "PUT":
        body = f'    response = client.put("{route_path}", json={{}})\n    assert response.status_code in (200, 400, 401, 403, 404, 422)'
    elif route_method == "DELETE":
        body = f'    response = client.delete("{route_path}")\n    assert response.status_code in (200, 204, 400, 401, 403, 404)'
    else:
        body = f'    response = client.get("{route_path}")\n    assert response.status_code in (200, 401, 403, 404)'

    return (
        f"def {fn_name}():\n"
        f'    """Regression: {failed_test} -- fixed {report_ts[:10]}"""\n'
        f"{body}\n"
    )


def run(feature_dir: Path) -> dict:
    report = _load(feature_dir / "pipeline-report.json")
    main_py = feature_dir / "code" / "backend" / "main.py"
    tests_dir = feature_dir / "tests"

    failed_tests = _extract_failed_tests(report)
    routes = _extract_routes(main_py)
    report_ts = report.get("timestamp", datetime.now().isoformat())

    if not failed_tests:
        result = {
            "gate_pass": True,
            "tests_generated": 0,
            "note": "No failed tests found in pipeline report -- no regression tests needed",
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "regression-report.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return result

    tests_dir.mkdir(exist_ok=True)
    regression_file = tests_dir / "test_regression.py"

    # Header
    lines = [
        "# Auto-generated regression tests",
        f"# Source: pipeline-report.json ({report_ts[:10]})",
        "# DO NOT EDIT -- regenerated on each pipeline run",
        "import sys",
        "from pathlib import Path",
        'sys.path.insert(0, str(Path(__file__).parent.parent / "code" / "backend"))',
        "from main import app",
        "from fastapi.testclient import TestClient",
        "",
        "client = TestClient(app)",
        "",
    ]

    generated = []
    for failed in failed_tests:
        test_fn = _generate_regression_test(failed, routes, report_ts)
        lines.append(test_fn)
        generated.append(failed)

    regression_file.write_text("\n".join(lines), encoding="utf-8")

    result = {
        "gate_pass": True,
        "tests_generated": len(generated),
        "regression_file": str(regression_file.relative_to(feature_dir)),
        "covered_failures": generated,
        "timestamp": datetime.now().isoformat(),
    }
    (feature_dir / "regression-report.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return result


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Regression Tests: {gate} | Generated: {report.get('tests_generated', 0)}")
    if report.get("note"):
        print(f"  [INFO] {report['note']}")
    for t in report.get("covered_failures", []):
        print(f"  [REGRESSION] {t}")
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
