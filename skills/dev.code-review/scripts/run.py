#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dev.code-review -- Staff Engineer mode + Adversarial Second Pass (8 checks).
gstack /review + /codex cross-model analysis pattern:
  Pass 1 (Static):      structural bugs, N+1, secrets, SQL injection (9 checks)
  Pass 2 (Adversarial): edge cases, race conditions, load assumptions (8 checks)
  Cross-analysis:       overlap = high confidence, unique = different perspective
Auto-fixes obvious mechanical issues. Flags ambiguous ones.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent

CRITICAL = "CRITICAL"
HIGH = "HIGH"
MEDIUM = "MEDIUM"
LOW = "LOW"


def _read(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def _load_prior_learnings(feature_dir: Path) -> dict:
    """gstack /learn: load relevant patterns before making recommendations."""
    knowledge_file = ROOT / ".vision" / "learn" / "knowledge.json"
    if not knowledge_file.exists():
        return {}
    try:
        knowledge = json.loads(knowledge_file.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}
    ctx_file = feature_dir / "context.analysis.json"
    feature_type = "general"
    if ctx_file.exists():
        try:
            ctx = json.loads(ctx_file.read_text(encoding="utf-8", errors="replace"))
            feature_type = ctx.get("domain", ctx.get("feature_type", "general"))
        except Exception:
            pass
    pat = knowledge.get("patterns", {}).get(feature_type, {})
    return {
        "feature_type": feature_type,
        "known_issues": pat.get("known_issues", []) if isinstance(pat, dict) else [],
        "code_standards": pat.get("code_standards", []) if isinstance(pat, dict) else [],
    }


# ── Pass 1: Static structural checks ─────────────────────────────────────────

def check_n_plus_one(content: str) -> list:
    """Detect N+1 query patterns: DB call inside a loop."""
    findings = []
    lines = content.splitlines()
    in_loop = False
    loop_indent = 0
    db_kw = re.compile(
        r'\b(session\.query|db\.query|\.filter\(|\.get\(|\.execute\('
        r'|cursor\.execute|\.fetchone|\.fetchall|\.first\(\)|\.all\(\))\b'
    )
    loop_pat = re.compile(r'^(\s*)(for |while )')
    for i, line in enumerate(lines, 1):
        lm = loop_pat.match(line)
        if lm:
            in_loop = True
            loop_indent = len(lm.group(1))
            continue
        if in_loop:
            curr = len(line) - len(line.lstrip())
            if line.strip() and curr <= loop_indent:
                in_loop = False
            elif db_kw.search(line):
                findings.append({
                    "severity": CRITICAL, "line": i, "code": line.strip()[:80],
                    "message": "N+1 query: DB call inside loop -- use batch query or eager loading",
                    "auto_fixable": False,
                })
    return findings


def check_hardcoded_secrets(content: str) -> list:
    """Detect hardcoded credentials."""
    findings = []
    patterns = [
        (re.compile(r'(?i)(password|secret|api_key|token|private_key)\s*=\s*["\'][^"\']{6,}["\']'), "Hardcoded credential"),
        (re.compile(r'AKIA[0-9A-Z]{16}'), "AWS Access Key ID"),
        (re.compile(r'sk-[A-Za-z0-9]{20,}'), "OpenAI API key"),
        (re.compile(r'(?i)bearer\s+[A-Za-z0-9\-._~+/]{20,}'), "Hardcoded Bearer token"),
    ]
    for i, line in enumerate(content.splitlines(), 1):
        if 'os.getenv' in line or 'os.environ' in line or 'settings.' in line:
            continue
        for pat, label in patterns:
            if pat.search(line):
                findings.append({
                    "severity": CRITICAL, "line": i, "code": line.strip()[:80],
                    "message": f"{label} detected -- use os.getenv() instead",
                    "auto_fixable": True,
                    "fix": "Replace with os.getenv('SECRET_NAME', '')",
                })
    return findings


def check_missing_input_validation(content: str) -> list:
    """Detect endpoints using raw request body without Pydantic validation."""
    findings = []
    raw_body = re.compile(r'request\.json\(\)|await request\.body\(\)|request\.form\(\)')
    direct_access = re.compile(r'\[[\'\"]\w+[\'\"]\]')
    for i, line in enumerate(content.splitlines(), 1):
        if raw_body.search(line) and direct_access.search(line):
            findings.append({
                "severity": HIGH, "line": i, "code": line.strip()[:80],
                "message": "Raw request body access without Pydantic validation -- trust boundary violation",
                "auto_fixable": False,
            })
    return findings


def check_sql_injection(content: str) -> list:
    """Detect SQL injection via string concatenation/formatting."""
    findings = []
    sql_concat = re.compile(
        r'(execute|query)\s*\(\s*[f"\'].*\{|'
        r'(execute|query)\s*\(\s*".*"\s*%\s*|'
        r'(execute|query)\s*\(\s*".*"\s*\+\s*'
    )
    for i, line in enumerate(content.splitlines(), 1):
        if sql_concat.search(line):
            findings.append({
                "severity": CRITICAL, "line": i, "code": line.strip()[:80],
                "message": "Potential SQL injection via string formatting -- use parameterized queries",
                "auto_fixable": False,
            })
    return findings


def check_race_conditions(content: str) -> list:
    """Detect common race condition patterns."""
    findings = []
    lines = content.splitlines()
    read_pat = re.compile(r'\.(get|filter|first)\(')
    write_pat = re.compile(r'\.(update|delete|add|commit)\(')
    prev_read = None
    for i, line in enumerate(lines, 1):
        if read_pat.search(line):
            prev_read = i
        elif write_pat.search(line) and prev_read and (i - prev_read) < 5:
            block = "\n".join(lines[prev_read - 1:i])
            if 'with_for_update' not in block and 'SELECT FOR UPDATE' not in block.upper():
                findings.append({
                    "severity": HIGH, "line": i, "code": line.strip()[:80],
                    "message": "Potential race condition: read-then-write without SELECT FOR UPDATE lock",
                    "auto_fixable": False,
                })
            prev_read = None
    payment_pat = re.compile(r'(charge|payment|debit|transfer|stripe\.)', re.IGNORECASE)
    idempotency_pat = re.compile(r'idempotency|idempotent_key|unique.*constraint', re.IGNORECASE)
    if any(payment_pat.search(l) for l in lines) and not any(idempotency_pat.search(l) for l in lines):
        findings.append({
            "severity": HIGH, "line": 0, "code": "(payment endpoint)",
            "message": "Payment endpoint without idempotency key -- concurrent charges can double-debit",
            "auto_fixable": False,
        })
    return findings


def check_missing_enum_handlers(content: str) -> list:
    """Detect if/elif chains on status/type without else."""
    findings = []
    lines = content.splitlines()
    for i, line in enumerate(lines):
        if re.search(r'if\s+\w+\.(status|type|state|role|kind)\s*==', line):
            j = i + 1
            has_else = False
            while j < len(lines) and j < i + 20:
                if re.match(r'\s*elif\s+', lines[j]):
                    j += 1
                    continue
                if re.match(r'\s*else\s*:', lines[j]):
                    has_else = True
                    break
                if lines[j].strip() and not lines[j].startswith(' ' * 4):
                    break
                j += 1
            if not has_else:
                findings.append({
                    "severity": MEDIUM, "line": i + 1, "code": line.strip()[:80],
                    "message": "if/elif on status/type without else -- new enum values silently ignored",
                    "auto_fixable": False,
                })
    return findings


def check_orphaned_resources(content: str) -> list:
    """Detect upload/create patterns without cleanup on failure."""
    findings = []
    lines = content.splitlines()
    upload_pat = re.compile(r'(upload|put_object|write|save)\s*\(', re.IGNORECASE)
    finally_pat = re.compile(r'^\s*finally\s*:')
    try_pat = re.compile(r'^\s*try\s*:')
    for i, line in enumerate(lines, 1):
        if upload_pat.search(line):
            ctx_start = max(0, i - 10)
            ctx = "\n".join(lines[ctx_start:i + 10])
            if try_pat.search(ctx) and not finally_pat.search(ctx):
                findings.append({
                    "severity": HIGH, "line": i, "code": line.strip()[:80],
                    "message": "File upload in try block without finally cleanup -- failed uploads leave orphaned files",
                    "auto_fixable": False,
                })
    return findings


def check_missing_rate_limiting(content: str) -> list:
    """Check if sensitive endpoints have rate limiting."""
    findings = []
    sensitive = re.compile(
        r'@app\.(post|put)\s*\(\s*["\']/(auth|login|register|password|reset|payment)',
        re.IGNORECASE
    )
    rate_limit = re.compile(r'(slowapi|limiter|RateLimitMiddleware|rate_limit)', re.IGNORECASE)
    if not rate_limit.search(content):
        for i, line in enumerate(content.splitlines(), 1):
            if sensitive.search(line):
                findings.append({
                    "severity": MEDIUM, "line": i, "code": line.strip()[:80],
                    "message": "Sensitive endpoint without rate limiting -- brute force risk",
                    "auto_fixable": False,
                })
    return findings


def check_completeness_gaps(content: str) -> list:
    """Flag TODO/FIXME/pass/NotImplementedError completeness gaps."""
    findings = []
    gap_patterns = [
        (re.compile(r'#\s*(TODO|FIXME|HACK|XXX)', re.IGNORECASE), "TODO/FIXME marker -- completeness gap"),
        (re.compile(r'pass\s*$'), "Empty function body (pass) -- not implemented"),
        (re.compile(r'raise\s+NotImplementedError'), "NotImplementedError -- stub not replaced"),
        (re.compile(r'#\s*placeholder', re.IGNORECASE), "Placeholder comment -- incomplete implementation"),
    ]
    for i, line in enumerate(content.splitlines(), 1):
        for pat, msg in gap_patterns:
            if pat.search(line):
                findings.append({
                    "severity": LOW, "line": i, "code": line.strip()[:80],
                    "message": msg, "auto_fixable": False,
                })
    return findings


# ── Pass 2: Adversarial checks (8 total) ─────────────────────────────────────

def adversarial_check_load_assumptions(content: str) -> list:
    """Adversarial: in-memory state + unbounded queries fail under load."""
    findings = []
    lines = content.splitlines()
    in_memory = re.compile(r'\b(global\s+\w+|_cache\s*=\s*\{|_store\s*=\s*\[)', re.IGNORECASE)
    for i, line in enumerate(lines, 1):
        if in_memory.search(line):
            findings.append({
                "severity": HIGH, "line": i, "code": line.strip()[:80],
                "message": "[ADVERSARIAL] In-memory state breaks under concurrent load or multi-process deploy",
                "pass": "adversarial", "auto_fixable": False,
            })
    query_pat = re.compile(r'\.all\(\)|fetchall\(\)')
    limit_pat = re.compile(r'\.limit\(|\.first\(|LIMIT\s+\d', re.IGNORECASE)
    for i, line in enumerate(lines, 1):
        if query_pat.search(line):
            ctx = "\n".join(lines[max(0, i - 3):i + 1])
            if not limit_pat.search(ctx):
                findings.append({
                    "severity": HIGH, "line": i, "code": line.strip()[:80],
                    "message": "[ADVERSARIAL] Unbounded query (.all() without .limit()) -- will OOM at scale",
                    "pass": "adversarial", "auto_fixable": False,
                })
    return findings


def adversarial_check_timing_attacks(content: str) -> list:
    """Adversarial: non-constant-time token/password comparison."""
    findings = []
    timing_pat = re.compile(
        r'(token|password|secret|key)\s*==\s*|==\s*(token|password|secret|key)',
        re.IGNORECASE
    )
    safe = re.compile(r'(hmac\.compare_digest|secrets\.compare_digest|secure_compare)', re.IGNORECASE)
    if not safe.search(content):
        for i, line in enumerate(content.splitlines(), 1):
            if timing_pat.search(line) and '==' in line:
                findings.append({
                    "severity": HIGH, "line": i, "code": line.strip()[:80],
                    "message": "[ADVERSARIAL] Token/password string comparison -- use hmac.compare_digest() to prevent timing attacks",
                    "pass": "adversarial", "auto_fixable": False,
                })
    return findings


def adversarial_check_error_info_leak(content: str) -> list:
    """Adversarial: exception details exposed in HTTP responses."""
    findings = []
    leak_pat = re.compile(r'(str\(e\)|str\(err\)|traceback\.format_exc|exception\.args)', re.IGNORECASE)
    response_pat = re.compile(r'(JSONResponse|HTTPException|raise.*detail)', re.IGNORECASE)
    for i, line in enumerate(content.splitlines(), 1):
        if leak_pat.search(line) and response_pat.search(line):
            findings.append({
                "severity": MEDIUM, "line": i, "code": line.strip()[:80],
                "message": "[ADVERSARIAL] Exception detail exposed in response -- leaks internal stack info to clients",
                "pass": "adversarial", "auto_fixable": False,
            })
    return findings


def adversarial_check_missing_auth_on_mutations(content: str) -> list:
    """Adversarial: POST/PUT/DELETE endpoints without auth dependency."""
    findings = []
    lines = content.splitlines()
    mutation = re.compile(r'@app\.(post|put|delete|patch)\s*\(', re.IGNORECASE)
    auth_dep = re.compile(r'(current_user|get_current_user|Depends.*auth|oauth2_scheme)', re.IGNORECASE)
    for i, line in enumerate(lines):
        if mutation.search(line):
            block = "\n".join(lines[i:min(i + 6, len(lines))])
            if not auth_dep.search(block):
                findings.append({
                    "severity": HIGH, "line": i + 1, "code": line.strip()[:80],
                    "message": "[ADVERSARIAL] Mutation endpoint without auth dependency -- unauthenticated writes possible",
                    "pass": "adversarial", "auto_fixable": False,
                })
    return findings


def adversarial_check_retry_logic(content: str) -> list:
    """Adversarial: external HTTP calls without retry logic."""
    findings = []
    external = re.compile(
        r'(requests\.(get|post|put)|httpx\.(get|post)|aiohttp|urllib\.request)',
        re.IGNORECASE
    )
    retry_pat = re.compile(r'(retry|backoff|tenacity|@retry|max_retries)', re.IGNORECASE)
    if not retry_pat.search(content):
        for i, line in enumerate(content.splitlines(), 1):
            if external.search(line):
                findings.append({
                    "severity": MEDIUM, "line": i, "code": line.strip()[:80],
                    "message": "[ADVERSARIAL] External HTTP call without retry logic -- transient failures will propagate",
                    "pass": "adversarial", "auto_fixable": False,
                })
                break
    return findings


def adversarial_check_broken_invariants(content: str) -> list:
    """Adversarial: direct state mutation without validation guard."""
    findings = []
    lines = content.splitlines()
    # Use two separate patterns to avoid quote mixing
    state_pat = re.compile(r'\.(status|state|role)\s*=\s*\S', re.IGNORECASE)
    guard_pat = re.compile(r'(if|assert|validate|check|allowed|permitted)', re.IGNORECASE)
    for i, line in enumerate(lines, 1):
        if state_pat.search(line) and '==' not in line:
            ctx = "\n".join(lines[max(0, i - 5):i])
            if not guard_pat.search(ctx):
                findings.append({
                    "severity": HIGH, "line": i, "code": line.strip()[:80],
                    "message": "[ADVERSARIAL] Direct state mutation without validation -- can break business invariants",
                    "pass": "adversarial", "auto_fixable": False,
                })
    return findings


def adversarial_check_stale_reads(content: str) -> list:
    """Adversarial: cache read-modify-write without re-fetch."""
    findings = []
    lines = content.splitlines()
    cache_read = re.compile(r'(cache\.get|session\.get|redis\.get)', re.IGNORECASE)
    cache_write = re.compile(r'(cache\.set|session\.set|redis\.set)', re.IGNORECASE)
    last_read = None
    for i, line in enumerate(lines, 1):
        if cache_read.search(line):
            last_read = i
        elif cache_write.search(line) and last_read and (i - last_read) < 10:
            block = "\n".join(lines[last_read - 1:i])
            if block.count('.get(') == 1:
                findings.append({
                    "severity": MEDIUM, "line": i, "code": line.strip()[:80],
                    "message": "[ADVERSARIAL] Stale read: cache read then write without re-fetch -- concurrent updates lost",
                    "pass": "adversarial", "auto_fixable": False,
                })
            last_read = None
    return findings


def adversarial_check_broken_backoff(content: str) -> list:
    """Adversarial: fixed sleep in retry loop (linear instead of exponential)."""
    findings = []
    lines = content.splitlines()
    sleep_pat = re.compile(r'(time\.sleep|asyncio\.sleep)\s*\(\s*(\d+)\s*\)')
    retry_loop = re.compile(r'for\s+\w+\s+in\s+range\s*\(\s*\d+\s*\)')
    in_retry = False
    for i, line in enumerate(lines, 1):
        if retry_loop.search(line):
            in_retry = True
        if in_retry:
            m = sleep_pat.search(line)
            if m:
                sleep_val = int(m.group(2))
                if sleep_val > 0:
                    findings.append({
                        "severity": LOW, "line": i, "code": line.strip()[:80],
                        "message": f"[ADVERSARIAL] Fixed sleep({sleep_val}s) in retry loop -- use exponential backoff: sleep(2**attempt)",
                        "pass": "adversarial", "auto_fixable": False,
                    })
                in_retry = False
    return findings


# ── Cross-analysis ────────────────────────────────────────────────────────────

def _cross_analyze(pass1: list, pass2: list) -> dict:
    """gstack /codex: overlap = high confidence (both passes caught it)."""
    def _norm(msg: str) -> str:
        return re.sub(r'^\[ADVERSARIAL\]\s*', '', msg).lower()[:60]

    p1 = {_norm(f["message"]) for f in pass1}
    p2 = {_norm(f["message"]) for f in pass2}
    overlap_keys = p1 & p2
    overlap = [f for f in pass1 if _norm(f["message"]) in overlap_keys]
    return {
        "overlap": overlap,
        "unique_static": [f for f in pass1 if _norm(f["message"]) not in overlap_keys],
        "unique_adversarial": [f for f in pass2 if _norm(f["message"]) not in overlap_keys],
        "overlap_count": len(overlap),
    }


# ── Auto-fix engine ───────────────────────────────────────────────────────────

def _apply_autofixes(main_py: Path, findings: list) -> list:
    """Apply mechanical auto-fixes for hardcoded secrets."""
    if not main_py.exists():
        return []
    content = main_py.read_text(encoding="utf-8", errors="replace")
    original = content
    applied = []

    secret_pat = re.compile(r'(?i)(password|secret|api_key|token)\s*=\s*(["\'])([^"\']{6,})\2')

    def _replace_secret(m):
        var_name = m.group(1).upper()
        applied.append(f"Auto-fixed: hardcoded {m.group(1)} -> os.getenv('{var_name}', '')")
        return f"{m.group(1)} = os.getenv('{var_name}', '')"

    fixable = [f for f in findings if f.get("auto_fixable") and f["severity"] == CRITICAL
               and "credential" in f["message"].lower()]
    if fixable:
        content = secret_pat.sub(_replace_secret, content)
        if "import os" not in content:
            content = "import os\n" + content

    if content != original:
        main_py.write_text(content, encoding="utf-8")
    return applied


# ── Main runner ───────────────────────────────────────────────────────────────

def run(feature_dir: Path) -> dict:
    main_py = feature_dir / "code" / "backend" / "main.py"

    prior = _load_prior_learnings(feature_dir)
    if prior.get("known_issues") or prior.get("code_standards"):
        print(f"  [PRIOR LEARNING] Domain: {prior['feature_type']}")
        for issue in prior.get("known_issues", [])[:2]:
            print(f"  [PRIOR LEARNING] Known issue: {issue[:70]}")
        for std in prior.get("code_standards", [])[:1]:
            print(f"  [PRIOR LEARNING] Standard: {std[:70]}")

    content = _read(main_py)
    if not content:
        report = {
            "gate_pass": True, "score": 100, "findings": [], "auto_fixed": [],
            "total_findings": 0, "timestamp": datetime.now().isoformat(),
            "note": "No backend code found -- skipping review",
        }
        (feature_dir / "code-review-report.json").write_text(
            json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return report

    # Pass 1: Static
    pass1 = []
    pass1 += check_n_plus_one(content)
    pass1 += check_hardcoded_secrets(content)
    pass1 += check_missing_input_validation(content)
    pass1 += check_sql_injection(content)
    pass1 += check_race_conditions(content)
    pass1 += check_missing_enum_handlers(content)
    pass1 += check_orphaned_resources(content)
    pass1 += check_missing_rate_limiting(content)
    pass1 += check_completeness_gaps(content)

    # Pass 2: Adversarial (8 checks -- 6.1.83)
    pass2 = []
    pass2 += adversarial_check_load_assumptions(content)
    pass2 += adversarial_check_timing_attacks(content)
    pass2 += adversarial_check_error_info_leak(content)
    pass2 += adversarial_check_missing_auth_on_mutations(content)
    pass2 += adversarial_check_retry_logic(content)
    pass2 += adversarial_check_broken_invariants(content)
    pass2 += adversarial_check_stale_reads(content)
    pass2 += adversarial_check_broken_backoff(content)

    cross = _cross_analyze(pass1, pass2)
    all_findings = pass1 + pass2
    auto_fixed = _apply_autofixes(main_py, all_findings)

    deductions = {CRITICAL: 25, HIGH: 10, MEDIUM: 5, LOW: 1}
    score = max(0, 100 - sum(deductions.get(f["severity"], 0) for f in all_findings))
    critical_count = sum(1 for f in all_findings if f["severity"] == CRITICAL)
    gate_pass = critical_count == 0 and score >= 80

    report = {
        "gate_pass": gate_pass,
        "score": score,
        "findings": all_findings,
        "auto_fixed": auto_fixed,
        "total_findings": len(all_findings),
        "by_severity": {
            CRITICAL: sum(1 for f in all_findings if f["severity"] == CRITICAL),
            HIGH:     sum(1 for f in all_findings if f["severity"] == HIGH),
            MEDIUM:   sum(1 for f in all_findings if f["severity"] == MEDIUM),
            LOW:      sum(1 for f in all_findings if f["severity"] == LOW),
        },
        "cross_analysis": {
            "overlap_count":      cross["overlap_count"],
            "unique_static":      len(cross["unique_static"]),
            "unique_adversarial": len(cross["unique_adversarial"]),
            "high_confidence":    [f["message"][:80] for f in cross["overlap"]],
        },
        "timestamp": datetime.now().isoformat(),
    }
    (feature_dir / "code-review-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Code Review: {gate} | Score: {report['score']}/100 | Findings: {report['total_findings']}")

    by_sev = report.get("by_severity", {})
    for sev in (CRITICAL, HIGH, MEDIUM, LOW):
        count = by_sev.get(sev, 0)
        if count:
            print(f"  {sev:<10} {count}")

    for f in report["findings"]:
        loc = f"L{f['line']}" if f["line"] else "global"
        print(f"  [{f['severity']}] {loc}: {f['message']}")

    for fix in report.get("auto_fixed", []):
        print(f"  [AUTO-FIXED] {fix}")

    ca = report.get("cross_analysis", {})
    if ca.get("overlap_count", 0) > 0 or ca.get("unique_adversarial", 0) > 0 or ca.get("unique_static", 0) > 0:
        print(f"\n  +" + "-" * 60 + "+")
        print(f"  | CROSS-MODEL ANALYSIS (gstack /codex pattern)" + " " * 15 + "|")
        print(f"  | Pass 1 = Static Reviewer  |  Pass 2 = Adversarial Reviewer" + " " * 1 + "|")
        print(f"  +" + "-" * 60 + "+")
        overlap = ca.get("overlap_count", 0)
        u_static = ca.get("unique_static", 0)
        u_adv = ca.get("unique_adversarial", 0)
        if overlap > 0:
            print(f"  [!!] HIGH CONFIDENCE ({overlap} findings caught by BOTH passes):")
            for msg in ca.get("high_confidence", []):
                print(f"       -> {msg[:70]}")
        if u_adv > 0:
            print(f"  [ADVERSARIAL] {u_adv} unique finding(s) only adversarial pass caught:")
            for f in report["findings"]:
                if f.get("pass") == "adversarial" and f["message"] not in str(ca.get("high_confidence", [])):
                    loc = f"L{f['line']}" if f.get("line") else "global"
                    print(f"       [{f['severity']}] {loc}: {f['message'][:65]}")
        if u_static > 0:
            print(f"  [STATIC]      {u_static} unique finding(s) only static pass caught")
        verdict = "BOTH AGREE" if overlap > 0 else ("ADVERSARIAL ONLY" if u_adv > 0 else "STATIC ONLY")
        print(f"  Verdict: {verdict} | Fix overlap findings first (highest confidence)")
        print(f"  +" + "-" * 60 + "+")

    if report.get("note"):
        print(f"  [INFO] {report['note']}")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
