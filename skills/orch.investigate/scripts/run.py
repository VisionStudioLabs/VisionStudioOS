#!/usr/bin/env python3
"""
orch.investigate -- Iron Law debugger.
No fixes without root cause investigation first.
Traces data flow, matches known patterns, stops after 3 failed hypotheses.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent

# ── Known bug pattern library ─────────────────────────────────────────────────
_PATTERNS = [
    {
        "id": "P001",
        "name": "Missing dependency",
        "signals": ["ModuleNotFoundError", "ImportError", "No module named"],
        "data_flow": "Python import -> sys.path -> site-packages",
        "hypothesis": "Required package not installed or not in requirements.txt",
        "fix_plan": "1. Check requirements.txt for missing package\n"
                    "2. Run: pip install <package>\n"
                    "3. Add to requirements.txt\n"
                    "4. Re-run pipeline",
        "confidence": 90,
    },
    {
        "id": "P002",
        "name": "Wrong import path",
        "signals": ["from code.", "ImportError: cannot import", "attempted relative import"],
        "data_flow": "test file -> sys.path -> backend module",
        "hypothesis": "Test file uses wrong import path (e.g. 'from code.main import' instead of sys.path insert)",
        "fix_plan": "1. Add sys.path.insert(0, str(Path(__file__).parent.parent / 'code' / 'backend'))\n"
                    "2. Change 'from code.main import app' to 'from main import app'\n"
                    "3. Re-run tests",
        "confidence": 85,
    },
    {
        "id": "P003",
        "name": "JWT / Auth failure",
        "signals": ["401", "Unauthorized", "JWT", "token", "credentials"],
        "data_flow": "request -> auth middleware -> JWT decode -> user lookup",
        "hypothesis": "JWT token missing, expired, or wrong secret key",
        "fix_plan": "1. Check JWT_SECRET_KEY env var is set\n"
                    "2. Verify token is passed in Authorization: Bearer <token> header\n"
                    "3. Check token expiry (default 15 min)\n"
                    "4. Re-generate token if expired",
        "confidence": 80,
    },
    {
        "id": "P004",
        "name": "Database connection failure",
        "signals": ["OperationalError", "connection refused", "could not connect", "DATABASE_URL"],
        "data_flow": "app startup -> SQLAlchemy engine -> PostgreSQL connection pool",
        "hypothesis": "DATABASE_URL not set or PostgreSQL not running",
        "fix_plan": "1. Check DATABASE_URL env var\n"
                    "2. Verify PostgreSQL is running (docker ps)\n"
                    "3. Test connection: psql $DATABASE_URL\n"
                    "4. Use SQLite fallback for testing: sqlite:///./test.db",
        "confidence": 85,
    },
    {
        "id": "P005",
        "name": "Pydantic validation error",
        "signals": ["ValidationError", "422", "value is not a valid", "field required"],
        "data_flow": "request body -> Pydantic model -> field validation -> handler",
        "hypothesis": "Request body missing required field or wrong type",
        "fix_plan": "1. Check Pydantic model definition for required fields\n"
                    "2. Verify test sends all required fields in JSON body\n"
                    "3. Check field types match (str vs int vs UUID)\n"
                    "4. Add Optional[] for non-required fields",
        "confidence": 88,
    },
    {
        "id": "P006",
        "name": "404 on valid endpoint",
        "signals": ["404", "Not Found", "assert response.status_code"],
        "data_flow": "request -> router -> route matching -> handler",
        "hypothesis": "Route not registered or URL path mismatch",
        "fix_plan": "1. Print app.routes to verify route exists\n"
                    "2. Check URL path exactly (trailing slash matters)\n"
                    "3. Verify router is included: app.include_router(router)\n"
                    "4. Check HTTP method matches (GET vs POST)",
        "confidence": 75,
    },
    {
        "id": "P007",
        "name": "Encoding / Unicode error",
        "signals": ["UnicodeDecodeError", "UnicodeEncodeError", "codec can't decode", "charmap"],
        "data_flow": "file read -> bytes -> decode -> string processing",
        "hypothesis": "File opened without encoding='utf-8' or Windows cp1252 default",
        "fix_plan": "1. Add encoding='utf-8', errors='replace' to all file open() calls\n"
                    "2. Set PYTHONIOENCODING=utf-8 env var\n"
                    "3. Use Path.read_text(encoding='utf-8', errors='replace')\n"
                    "4. Never use open() without explicit encoding",
        "confidence": 92,
    },
    {
        "id": "P008",
        "name": "Race condition / concurrent write",
        "signals": ["IntegrityError", "duplicate key", "UNIQUE constraint", "concurrent"],
        "data_flow": "request A -> read -> request B -> read -> A write -> B write (conflict)",
        "hypothesis": "Two concurrent requests writing same resource without lock",
        "fix_plan": "1. Add SELECT FOR UPDATE on the read before write\n"
                    "2. Use database-level unique constraint\n"
                    "3. Add idempotency key to prevent duplicate processing\n"
                    "4. Use optimistic locking (version field)",
        "confidence": 70,
    },
    {
        "id": "P009",
        "name": "CORS error",
        "signals": ["CORS", "Access-Control-Allow-Origin", "cross-origin", "preflight"],
        "data_flow": "browser -> preflight OPTIONS -> CORS middleware -> response headers",
        "hypothesis": "CORSMiddleware not configured or wrong allowed origins",
        "fix_plan": "1. Add CORSMiddleware to FastAPI app\n"
                    "2. Set allow_origins=['*'] for development\n"
                    "3. Set specific origins for production\n"
                    "4. Ensure allow_methods and allow_headers are set",
        "confidence": 88,
    },
    {
        "id": "P010",
        "name": "Test isolation failure",
        "signals": ["test_", "passed", "failed", "fixture", "conftest"],
        "data_flow": "test setup -> shared state -> test A -> test B (contaminated)",
        "hypothesis": "Tests share mutable state (DB, global var) without cleanup",
        "fix_plan": "1. Use TestClient with fresh app instance per test\n"
                    "2. Use in-memory SQLite for test DB\n"
                    "3. Add teardown to clean shared state\n"
                    "4. Use pytest fixtures with scope='function'",
        "confidence": 72,
    },
]


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _extract_error_signals(report: dict) -> list:
    """Extract error signals from pipeline report."""
    signals = []
    results = report.get("results", {})

    # Stage 7 test failures
    unit = results.get("stage7_testing", {}).get("unit", {})
    output = unit.get("output", "") or ""
    for line in output.splitlines():
        if any(kw in line for kw in ["ERROR", "FAILED", "Error:", "Exception:"]):
            signals.append(line.strip()[:200])

    # Stage 8 security issues
    sec = results.get("stage8_security", {})
    if sec.get("issues"):
        signals.extend(str(i)[:100] for i in sec["issues"][:5])

    # Stage 13 local test
    stage13 = results.get("stage13_local", {})
    if not stage13.get("verified"):
        signals.append("stage13: local test not verified")

    return signals[:20]


def _match_patterns(signals: list, known_issues: list) -> list:
    """Match error signals against known bug patterns. Returns ranked hypotheses."""
    matches = []
    signal_text = " ".join(signals).lower()

    for pat in _PATTERNS:
        score = 0
        matched_signals = []
        for sig in pat["signals"]:
            if sig.lower() in signal_text:
                score += pat["confidence"]
                matched_signals.append(sig)
        if score > 0:
            matches.append({
                "pattern_id": pat["id"],
                "name": pat["name"],
                "confidence": min(score, 99),
                "matched_signals": matched_signals,
                "data_flow": pat["data_flow"],
                "hypothesis": pat["hypothesis"],
                "fix_plan": pat["fix_plan"],
            })

    # Also check known_issues from knowledge.json
    for issue in known_issues[:5]:
        if any(sig.lower() in issue.lower() for sig in signal_text.split()):
            matches.append({
                "pattern_id": "KNOWN",
                "name": f"Known issue from history: {issue[:60]}",
                "confidence": 65,
                "matched_signals": [issue[:80]],
                "data_flow": "historical pattern",
                "hypothesis": f"Previously seen: {issue[:100]}",
                "fix_plan": "Check knowledge.json for previous fix that worked",
            })

    # Sort by confidence descending
    matches.sort(key=lambda x: -x["confidence"])
    return matches[:5]  # top 5 hypotheses


def _trace_data_flow(main_py: Path, signals: list) -> list:
    """Trace data flow from entry point to failure point."""
    if not main_py.exists():
        return ["main.py not found -- cannot trace data flow"]

    content = main_py.read_text(encoding="utf-8", errors="replace")
    flow = []

    # Entry points
    routes = re.findall(r'@app\.(get|post|put|delete)\s*\(\s*["\']([^"\']+)["\']', content)
    if routes:
        flow.append(f"Entry points: {len(routes)} routes registered")
        for method, path in routes[:5]:
            flow.append(f"  {method.upper()} {path}")

    # Middleware
    if "CORSMiddleware" in content:
        flow.append("Middleware: CORSMiddleware present")
    else:
        flow.append("Middleware: CORSMiddleware MISSING")

    if "RateLimitMiddleware" in content or "slowapi" in content:
        flow.append("Middleware: Rate limiting present")

    # Auth
    if "jwt" in content.lower() or "JWT" in content:
        flow.append("Auth: JWT authentication present")
    if "oauth2" in content.lower():
        flow.append("Auth: OAuth2 scheme present")

    # DB
    if "SessionLocal" in content or "get_db" in content:
        flow.append("DB: SQLAlchemy session dependency present")
    if "DATABASE_URL" in content:
        flow.append("DB: DATABASE_URL referenced")

    # Error in signal context
    for sig in signals[:3]:
        if ":" in sig:
            flow.append(f"Error signal: {sig[:100]}")

    return flow


def _check_architecture_smell(signals: list, hypotheses: list) -> str:
    """After 3 failed hypotheses, check for architectural issues."""
    if len(hypotheses) < 3:
        return ""

    smells = []
    signal_text = " ".join(signals).lower()

    if "timeout" in signal_text:
        smells.append("Synchronous blocking call in async handler -- use background task")
    if "memory" in signal_text or "oom" in signal_text:
        smells.append("Loading entire dataset into memory -- use pagination/streaming")
    if "circular" in signal_text:
        smells.append("Circular import -- restructure module dependencies")
    if "deadlock" in signal_text:
        smells.append("DB deadlock -- review transaction scope and lock order")
    if len(signals) > 10:
        smells.append("Too many error signals -- likely cascading failure from single root cause")

    if smells:
        return "ARCHITECTURE SMELL: " + "; ".join(smells)
    return "No architectural smell detected -- root cause likely in implementation details"


def run(feature_dir: Path) -> dict:
    report = _load(feature_dir / "pipeline-report.json")
    knowledge_file = ROOT / ".vision" / "learn" / "knowledge.json"
    knowledge = _load(knowledge_file)

    # Extract known issues for this feature type
    feature_type = "general"
    ctx = _load(feature_dir / "context.analysis.json")
    if ctx:
        feature_type = ctx.get("domain", ctx.get("feature_type", "general"))
    known_issues = knowledge.get("patterns", {}).get(feature_type, {}).get("known_issues", [])
    required_deps = knowledge.get("patterns", {}).get(feature_type, {}).get("required_deps", [])
    code_standards = knowledge.get("patterns", {}).get(feature_type, {}).get("code_standards", [])

    # A1: Iron Law -- auto-freeze investigation scope via ops.guard
    # gstack: /investigate activates /freeze automatically
    guard_script = ROOT / "skills" / "ops.guard" / "scripts" / "run.py"
    freeze_path = feature_dir / "code" / "backend"
    if guard_script.exists() and freeze_path.exists():
        import subprocess as _sp
        _sp.run(
            [sys.executable, str(guard_script), str(feature_dir), "freeze", str(freeze_path)],
            capture_output=True, encoding="utf-8", errors="replace", cwd=str(ROOT)
        )
        print(f"  [IRON LAW] Edits frozen to: {freeze_path.relative_to(ROOT)}")
        print(f"  [IRON LAW] No fixes outside investigation scope. Run 'vision guard unfreeze' when done.")

    # gstack /learn: "Prior learning applied" -- show relevant patterns before investigation
    if known_issues or required_deps or code_standards:
        print(f"  [PRIOR LEARNING] Domain: {feature_type}")
        if known_issues:
            print(f"  [PRIOR LEARNING] {len(known_issues)} known issues from history:")
            for issue in known_issues[:3]:
                print(f"    - {issue[:80]}")
        if required_deps:
            print(f"  [PRIOR LEARNING] Required deps: {', '.join(required_deps[:5])}")
        if code_standards:
            print(f"  [PRIOR LEARNING] Code standards: {code_standards[0][:60]}")
        print("")

    # Step 1: Extract error signals
    signals = _extract_error_signals(report)
    if not signals:
        # No pipeline report -- check test output directly
        for test_file in (feature_dir / "tests").glob("*.py") if (feature_dir / "tests").exists() else []:
            pass  # no output to parse without running

    # Step 2: Trace data flow
    main_py = feature_dir / "code" / "backend" / "main.py"
    data_flow = _trace_data_flow(main_py, signals)

    # Step 3: Match patterns → ranked hypotheses
    hypotheses = _match_patterns(signals, known_issues)

    # Step 4: Architecture smell check (if 3+ hypotheses = complex failure)
    arch_note = _check_architecture_smell(signals, hypotheses)

    # Step 5: Iron Law verdict
    if not signals:
        verdict = "NO_ERRORS_FOUND"
        iron_law_status = "No error signals detected -- pipeline may be passing"
    elif hypotheses:
        top = hypotheses[0]
        verdict = "ROOT_CAUSE_IDENTIFIED"
        iron_law_status = (
            f"Top hypothesis ({top['confidence']}% confidence): {top['name']}\n"
            f"  Data flow: {top['data_flow']}\n"
            f"  Hypothesis: {top['hypothesis']}"
        )
    else:
        verdict = "UNKNOWN_ROOT_CAUSE"
        iron_law_status = "No pattern match found -- manual investigation required"

    gate_pass = verdict in ("ROOT_CAUSE_IDENTIFIED", "NO_ERRORS_FOUND")

    result = {
        "gate_pass":        gate_pass,
        "verdict":          verdict,
        "iron_law_status":  iron_law_status,
        "feature_type":     feature_type,
        "signals_found":    len(signals),
        "signals":          signals[:10],
        "data_flow":        data_flow,
        "hypotheses":       hypotheses,
        "arch_note":        arch_note,
        "fix_plan":         hypotheses[0]["fix_plan"] if hypotheses else "Manual investigation required",
        "timestamp":        datetime.now().isoformat(),
    }

    out = feature_dir / "investigation-report.json"
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def _confidence_bar(confidence: int, width: int = 20) -> str:
    """6.1.84: ASCII confidence bar chart.
    e.g. confidence=85 -> [#################...] 85%
    """
    filled = round(confidence / 100 * width)
    bar = '#' * filled + '.' * (width - filled)
    return f'[{bar}] {confidence}%'


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    print(f"Investigation: {report['verdict']} | Signals: {report['signals_found']} | Hypotheses: {len(report['hypotheses'])}")
    print(f"\n[IRON LAW] {report['iron_law_status']}")

    if report["hypotheses"]:
        # 6.1.84: ASCII confidence bar chart for each hypothesis
        print(f"\n[HYPOTHESES] Ranked by confidence:")
        print(f"  {'#':<3} {'Confidence':<24} {'Pattern':<30} Signals")
        print(f"  {'-'*3} {'-'*24} {'-'*30} {'-'*20}")
        for i, h in enumerate(report["hypotheses"], 1):
            bar = _confidence_bar(h['confidence'])
            name = h['name'][:28]
            sigs = ', '.join(h['matched_signals'][:2])[:20]
            print(f"  {i:<3} {bar:<24} {name:<30} {sigs}")

        print(f"\n[FIX PLAN] {report['hypotheses'][0]['name']}:")
        for line in report["fix_plan"].splitlines():
            print(f"  {line}")

    if report["data_flow"]:
        print(f"\n[DATA FLOW]")
        for line in report["data_flow"]:
            print(f"  {line}")

    if report["arch_note"]:
        print(f"\n[ARCH] {report['arch_note']}")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
