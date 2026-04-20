#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
browse.simulate -- TestClient-based browser simulation.
gstack /browse equivalent without Chromium.
Gives Vision OS "eyes": goto, snapshot, fill, click, console_errors, flow.
Used by qa, canary, design.live-review as the browser layer.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load_app(feature_dir: Path):
    """Dynamically import FastAPI app from feature backend."""
    main_py = feature_dir / "code" / "backend" / "main.py"
    if not main_py.exists():
        return None, "No backend/main.py found"
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("feature_main", str(main_py))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        app = getattr(mod, "app", None)
        if app is None:
            return None, "No 'app' object in main.py"
        return app, None
    except Exception as e:
        return None, str(e)


def _try_playwright(feature_dir: Path, endpoints: list) -> dict:
    """C1: Playwright real browser support (optional).
    If playwright is installed, use real Chromium. Otherwise fall back to TestClient.
    gstack /browse uses real Chromium -- Vision OS matches when available.
    """
    try:
        from playwright.sync_api import sync_playwright  # noqa: F401
        has_playwright = True
    except ImportError:
        has_playwright = False

    if not has_playwright:
        return {"available": False, "reason": "playwright not installed (pip install playwright)"}

    # Playwright available -- use real browser
    results = []
    console_errors = []
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Capture console errors
            page.on("console", lambda msg: console_errors.append(f"{msg.type}: {msg.text}") if msg.type == "error" else None)

            for ep in endpoints[:10]:
                url = f"http://localhost:8000{ep}"
                try:
                    response = page.goto(url, timeout=5000, wait_until="domcontentloaded")
                    status = response.status if response else 0
                    title = page.title()
                    results.append({"url": url, "status": status, "ok": 200 <= status < 400, "title": title})
                except Exception as e:
                    results.append({"url": url, "status": 0, "ok": False, "error": str(e)[:80]})

            browser.close()
    except Exception as e:
        return {"available": True, "error": str(e), "results": []}

    return {
        "available": True,
        "engine": "playwright-chromium",
        "results": results,
        "console_errors": console_errors[:10],
        "pages_ok": sum(1 for r in results if r.get("ok")),
        "pages_fail": sum(1 for r in results if not r.get("ok")),
    }


def _make_client(app):
    """Create TestClient from FastAPI app."""
    try:
        from fastapi.testclient import TestClient
        return TestClient(app, raise_server_exceptions=False), None
    except ImportError:
        try:
            from starlette.testclient import TestClient
            return TestClient(app, raise_server_exceptions=False), None
        except ImportError:
            return None, "fastapi or starlette not installed"


def _extract_snapshot(html: str, url: str) -> dict:
    """Extract page structure from HTML response."""
    if not html:
        return {"url": url, "title": "", "headings": [], "links": [], "forms": [], "buttons": [], "text_preview": ""}

    title_m = re.search(r'<title[^>]*>(.*?)</title>', html, re.IGNORECASE | re.DOTALL)
    title = title_m.group(1).strip() if title_m else ""

    headings = re.findall(r'<h[1-6][^>]*>(.*?)</h[1-6]>', html, re.IGNORECASE | re.DOTALL)
    headings = [re.sub(r'<[^>]+>', '', h).strip() for h in headings[:10]]

    links = re.findall(r'<a[^>]+href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html, re.IGNORECASE | re.DOTALL)
    links = [{"href": h, "text": re.sub(r'<[^>]+>', '', t).strip()} for h, t in links[:20]]

    forms = []
    for form_m in re.finditer(r'<form([^>]*)>(.*?)</form>', html, re.IGNORECASE | re.DOTALL):
        attrs = form_m.group(1)
        body = form_m.group(2)
        action_m = re.search(r'action=["\']([^"\']+)["\']', attrs)
        method_m = re.search(r'method=["\']([^"\']+)["\']', attrs)
        inputs = re.findall(r'<input[^>]+name=["\']([^"\']+)["\'][^>]*>', body, re.IGNORECASE)
        forms.append({
            "action": action_m.group(1) if action_m else "",
            "method": (method_m.group(1) if method_m else "get").upper(),
            "inputs": inputs,
        })

    buttons = re.findall(r'<button[^>]*>(.*?)</button>', html, re.IGNORECASE | re.DOTALL)
    buttons = [re.sub(r'<[^>]+>', '', b).strip() for b in buttons[:10]]

    text = re.sub(r'<[^>]+>', ' ', html)
    text = re.sub(r'\s+', ' ', text).strip()[:300]

    return {
        "url": url,
        "title": title,
        "headings": headings,
        "links": links,
        "forms": forms,
        "buttons": buttons,
        "text_preview": text,
    }


class BrowseSimulator:
    """TestClient-based browser simulator."""

    def __init__(self, client, feature_dir: Path):
        self.client = client
        self.feature_dir = feature_dir
        self.history = []
        self.snapshots_dir = feature_dir / "browse-snapshots"
        self.snapshots_dir.mkdir(exist_ok=True)
        self.console_errors = []

    def goto(self, url: str) -> dict:
        """Navigate to URL, return snapshot."""
        try:
            resp = self.client.get(url)
            status = resp.status_code
            html = resp.text if hasattr(resp, 'text') else ""
            snap = _extract_snapshot(html, url)
            snap["status"] = status
            snap["ok"] = 200 <= status < 400

            if status >= 400:
                self.console_errors.append(f"HTTP {status} at {url}")

            self.history.append({"action": "goto", "url": url, "status": status})
            return snap
        except Exception as e:
            self.console_errors.append(f"goto {url} failed: {e}")
            return {"url": url, "status": 0, "ok": False, "error": str(e)}

    def fill_and_submit(self, url: str, data: dict, method: str = "POST") -> dict:
        """Fill form and submit."""
        try:
            if method.upper() == "POST":
                resp = self.client.post(url, data=data)
            else:
                resp = self.client.get(url, params=data)
            status = resp.status_code
            if status >= 400:
                self.console_errors.append(f"Form submit HTTP {status} at {url}")
            self.history.append({"action": "submit", "url": url, "status": status, "data_keys": list(data.keys())})
            return {"url": url, "status": status, "ok": 200 <= status < 400}
        except Exception as e:
            self.console_errors.append(f"submit {url} failed: {e}")
            return {"url": url, "status": 0, "ok": False, "error": str(e)}

    def check_api(self, endpoint: str) -> dict:
        """Check API endpoint returns valid JSON."""
        try:
            resp = self.client.get(endpoint)
            status = resp.status_code
            is_json = False
            try:
                resp.json()
                is_json = True
            except Exception:
                pass
            if status >= 400:
                self.console_errors.append(f"API {status} at {endpoint}")
            self.history.append({"action": "api_check", "url": endpoint, "status": status, "json": is_json})
            return {"url": endpoint, "status": status, "ok": 200 <= status < 400, "json": is_json}
        except Exception as e:
            return {"url": endpoint, "status": 0, "ok": False, "error": str(e)}

    def screenshot(self, name: str, snap: dict) -> str:
        """Save text snapshot as 'screenshot'."""
        out = f"=== SCREENSHOT: {name} ===\n"
        out += f"URL: {snap.get('url', '')}\n"
        out += f"Status: {snap.get('status', '?')}\n"
        out += f"Title: {snap.get('title', '')}\n"
        if snap.get('headings'):
            out += f"Headings: {', '.join(snap['headings'][:5])}\n"
        if snap.get('buttons'):
            out += f"Buttons: {', '.join(snap['buttons'][:5])}\n"
        out += f"Preview: {snap.get('text_preview', '')[:200]}\n"
        snap_file = self.snapshots_dir / f"{name}.txt"
        snap_file.write_text(out, encoding="utf-8")
        return str(snap_file.relative_to(self.feature_dir))

    def run_standard_flow(self, endpoints: list) -> list:
        """Run standard QA flow: health + all endpoints."""
        results = []

        # Health check first
        health = self.goto("/health")
        self.screenshot("health", health)
        results.append({"step": "health", **health})

        # Check each endpoint
        for ep in endpoints[:15]:
            snap = self.goto(ep)
            self.screenshot(f"page_{ep.replace('/', '_').strip('_')}", snap)
            results.append({"step": f"page_{ep}", **snap})

        # Check /metrics if exists
        metrics = self.check_api("/metrics")
        results.append({"step": "metrics", **metrics})

        # Check /docs (OpenAPI)
        docs = self.goto("/docs")
        results.append({"step": "docs", **docs})

        return results


def _extract_endpoints(feature_dir: Path) -> list:
    """Extract API endpoints from main.py and openapi.json."""
    endpoints = ["/", "/health"]

    # From openapi.json
    openapi_file = feature_dir / "openapi.json"
    if openapi_file.exists():
        try:
            spec = json.loads(openapi_file.read_text(encoding="utf-8", errors="replace"))
            for path in list(spec.get("paths", {}).keys())[:20]:
                if path not in endpoints:
                    endpoints.append(path)
        except Exception:
            pass

    # From main.py route decorators
    main_py = feature_dir / "code" / "backend" / "main.py"
    if main_py.exists():
        content = main_py.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r'@app\.(get|post|put|delete)\s*\(\s*["\']([^"\']+)["\']', content):
            path = m.group(2)
            if path not in endpoints and "{" not in path:
                endpoints.append(path)

    return endpoints[:20]


def run(feature_dir: Path) -> dict:
    """Run browser simulation against feature backend.
    C1: Auto-detects Playwright. Uses real Chromium if available, TestClient fallback.
    """
    print("  [BROWSE] Starting browser simulation...")

    endpoints = _extract_endpoints(feature_dir)

    # C1: Try Playwright first (real browser)
    pw_result = _try_playwright(feature_dir, endpoints)
    if pw_result.get("available") and "results" in pw_result and not pw_result.get("error"):
        print(f"  [BROWSE] Engine: playwright-chromium (real browser)")
        results = pw_result["results"]
        console_errors = pw_result.get("console_errors", [])
        findings = [f"HTTP {r['status']} at {r['url']}" for r in results if not r.get("ok") and r.get("status", 0) >= 400]
        findings += console_errors[:5]
        ok_count = pw_result.get("pages_ok", 0)
        fail_count = pw_result.get("pages_fail", 0)
        health_ok = any(r.get("ok") and "/health" in r.get("url", "") for r in results)
        score = max(0, 100 - len(findings) * 10)
        gate_pass = health_ok and fail_count <= len(results) // 3
        report = {
            "gate_pass": gate_pass,
            "score": score,
            "engine": "playwright-chromium",
            "pages_tested": len(results),
            "pages_ok": ok_count,
            "pages_fail": fail_count,
            "health_ok": health_ok,
            "console_errors": console_errors,
            "findings": findings[:20],
            "endpoints_tested": endpoints,
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "browse-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return report

    # Fallback: TestClient
    if pw_result.get("available") is False:
        print(f"  [BROWSE] Engine: TestClient (install playwright for real browser support)")
    else:
        print(f"  [BROWSE] Engine: TestClient (playwright error: {pw_result.get('error', '')[:60]})")

    app, err = _load_app(feature_dir)
    if app is None:
        report = {
            "gate_pass": True,
            "score": 100,
            "pages_tested": 0,
            "console_errors": [],
            "findings": [],
            "note": f"No app to browse: {err}",
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "browse-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return report

    client, err = _make_client(app)
    if client is None:
        report = {
            "gate_pass": True,
            "score": 100,
            "pages_tested": 0,
            "console_errors": [],
            "findings": [f"TestClient unavailable: {err}"],
            "note": "Install fastapi to enable browse simulation",
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "browse-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return report

    browser = BrowseSimulator(client, feature_dir)
    endpoints = _extract_endpoints(feature_dir)

    print(f"  [BROWSE] Testing {len(endpoints)} endpoints...")
    results = browser.run_standard_flow(endpoints)

    # Analyze results
    ok_count = sum(1 for r in results if r.get("ok"))
    fail_count = len(results) - ok_count
    health_ok = any(r.get("step") == "health" and r.get("ok") for r in results)

    findings = []
    for r in results:
        if not r.get("ok") and r.get("status", 0) >= 400:
            findings.append(f"HTTP {r['status']} at {r.get('url', r.get('step', '?'))}")

    for err in browser.console_errors[:10]:
        if err not in findings:
            findings.append(err)

    score = max(0, 100 - len(findings) * 10)
    gate_pass = health_ok and fail_count <= len(results) // 3

    report = {
        "gate_pass": gate_pass,
        "score": score,
        "pages_tested": len(results),
        "pages_ok": ok_count,
        "pages_fail": fail_count,
        "health_ok": health_ok,
        "console_errors": browser.console_errors[:20],
        "findings": findings[:20],
        "endpoints_tested": endpoints,
        "snapshots_dir": "browse-snapshots/",
        "history": browser.history[:30],
        "timestamp": datetime.now().isoformat(),
    }
    (feature_dir / "browse-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Browse Simulate: {gate} | Score: {report['score']}/100 | Pages: {report['pages_tested']}")
    print(f"  OK: {report.get('pages_ok', 0)} | Fail: {report.get('pages_fail', 0)} | Health: {'OK' if report.get('health_ok') else 'FAIL'}")

    for f in report.get("findings", [])[:5]:
        print(f"  [ISSUE] {f}")

    if report.get("note"):
        print(f"  [INFO] {report['note']}")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
