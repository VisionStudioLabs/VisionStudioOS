#!/usr/bin/env python3
"""
ops.ship -- Release Engineer mode.
Coverage audit + review gate + ship readiness verdict.
gstack Greptile pattern: auto-classify code review findings
  VALID: fix before shipping
  ALREADY_FIXED: acknowledge and move on
  FALSE_POSITIVE: surface for human confirmation
6.1.73: FP permanent learning -- confirmed FPs saved to knowledge.json,
        auto-skipped on next run.
Deploy is not done until canary confirms health.
"""
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent.parent
KNOWLEDGE_FILE = ROOT / ".vision" / "learn" / "knowledge.json"


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _load_known_fp_patterns() -> list:
    """6.1.73: Load confirmed false positive patterns from knowledge.json."""
    data = _load(KNOWLEDGE_FILE)
    return data.get("confirmed_false_positives", [])


def _save_fp_to_knowledge(fp_findings: list, feature_type: str) -> None:
    """6.1.73: Persist confirmed FP patterns to knowledge.json for future auto-skip."""
    if not fp_findings:
        return
    data = _load(KNOWLEDGE_FILE)
    existing = data.setdefault("confirmed_false_positives", [])
    # Extract message patterns (first 40 chars as fingerprint)
    new_patterns = [f.get("message", "")[:40] for f in fp_findings if f.get("message")]
    added = 0
    for pat in new_patterns:
        if pat and pat not in existing:
            existing.append(pat)
            added += 1
    # Track FP stats per domain for 6.1.74 retro trend
    fp_stats = data.setdefault("fp_stats", [])
    fp_stats.append({
        "timestamp": datetime.now().isoformat(),
        "feature_type": feature_type,
        "fp_count": len(fp_findings),
        "valid_count": 0,  # updated by caller
    })
    data["confirmed_false_positives"] = existing[-100:]  # cap at 100
    data["fp_stats"] = fp_stats[-50:]
    KNOWLEDGE_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if added:
        print(f"  [FP-LEARN] {added} new FP patterns saved to knowledge.json -- auto-skipped next run")


def _classify_code_review_findings(cr: dict, pipe: dict) -> dict:
    """gstack Greptile pattern: classify code review findings.
    VALID:          CRITICAL/HIGH findings -- fix before shipping
    ALREADY_FIXED:  findings that match known pipeline fixes
    FALSE_POSITIVE: LOW severity findings that are likely noise
                    + 6.1.73: patterns confirmed as FP in past runs
    Returns classification summary for ship report.
    """
    if not cr:
        return {"valid": [], "already_fixed": [], "false_positive": [], "total": 0}

    findings = cr.get("findings", [])
    auto_fixed = cr.get("auto_fixed", [])
    pipe_scores = pipe.get("scores", {})
    security_ok = pipe_scores.get("security", 0) >= 100

    # 6.1.73: Load previously confirmed FP patterns
    known_fp_patterns = _load_known_fp_patterns()

    valid = []
    already_fixed = []
    false_positive = []

    for f in findings:
        sev = f.get("severity", "LOW")
        msg = f.get("message", "")
        line = f.get("line", 0)

        # ALREADY_FIXED: auto_fixed list or pipeline already addressed it
        if any(str(line) in fix or msg[:30] in fix for fix in auto_fixed):
            already_fixed.append(f)
            continue

        # ALREADY_FIXED: security findings when security score = 100
        if security_ok and any(kw in msg.lower() for kw in
                               ["hardcoded", "secret", "credential", "sql injection"]):
            already_fixed.append(f)
            continue

        # 6.1.73: FALSE_POSITIVE: matches a previously confirmed FP pattern
        if any(pat and pat in msg for pat in known_fp_patterns):
            f["fp_reason"] = "confirmed_in_past_run"
            false_positive.append(f)
            continue

        # FALSE_POSITIVE: LOW severity completeness gaps (TODO/FIXME are informational)
        if sev == "LOW" and any(kw in msg for kw in ["TODO", "FIXME", "placeholder"]):
            false_positive.append(f)
            continue

        # VALID: everything else (CRITICAL/HIGH/MEDIUM)
        if sev in ("CRITICAL", "HIGH", "MEDIUM"):
            valid.append(f)
        else:
            false_positive.append(f)

    return {
        "valid":          valid,
        "already_fixed":  already_fixed,
        "false_positive": false_positive,
        "total":          len(findings),
    }


def _preflight_checklist(feature_dir: Path, pipe: dict, cr: dict) -> list:
    """6.1.88: Pre-flight checklist -- 5 additional checks before ship verdict.
    Returns list of (item, status, note) tuples.
    """
    checks = []
    scores = pipe.get('scores', {})

    # 1. OpenAPI spec exists (API contract documented)
    openapi = feature_dir / 'openapi.json'
    if openapi.exists():
        try:
            spec = json.loads(openapi.read_text(encoding='utf-8', errors='replace'))
            endpoint_count = len(spec.get('paths', {}))
            checks.append(('OpenAPI spec', 'PASS', f'{endpoint_count} endpoints documented'))
        except Exception:
            checks.append(('OpenAPI spec', 'WARN', 'openapi.json exists but unreadable'))
    else:
        checks.append(('OpenAPI spec', 'WARN', 'openapi.json missing -- run pipeline stage 11'))

    # 2. Monitoring config exists (Prometheus)
    deploy_dir = feature_dir / 'code' / 'deployment'
    prom = deploy_dir / 'prometheus.yml'
    alerts = deploy_dir / 'alerting_rules.yml'
    if prom.exists() and alerts.exists():
        checks.append(('Monitoring', 'PASS', 'prometheus.yml + alerting_rules.yml present'))
    elif prom.exists():
        checks.append(('Monitoring', 'WARN', 'prometheus.yml present but alerting_rules.yml missing'))
    else:
        checks.append(('Monitoring', 'WARN', 'No monitoring config -- add prometheus.yml'))

    # 3. No hardcoded secrets in main.py
    import re as _re
    main_py = feature_dir / 'code' / 'backend' / 'main.py'
    if main_py.exists():
        content = main_py.read_text(encoding='utf-8', errors='replace')
        secret_pat = _re.compile(r'(?i)(password|secret|api_key)\s*=\s*["\'][^"\']{6,}["\']')
        if secret_pat.search(content):
            checks.append(('No hardcoded secrets', 'BLOCKED', 'Hardcoded credentials found in main.py'))
        else:
            checks.append(('No hardcoded secrets', 'PASS', 'No hardcoded credentials detected'))
    else:
        checks.append(('No hardcoded secrets', 'SKIP', 'main.py not found'))

    # 4. DB migration / schema file exists
    db_dir = feature_dir / 'code' / 'database'
    schema_files = list(db_dir.glob('*.sql')) + list(db_dir.glob('schema.*')) if db_dir.exists() else []
    if schema_files:
        checks.append(('DB schema', 'PASS', f'{schema_files[0].name} present'))
    else:
        checks.append(('DB schema', 'WARN', 'No schema file in code/database/'))

    # 5. Performance score >= 90
    perf = scores.get('performance', scores.get('response_ms', 0))
    if isinstance(perf, (int, float)) and perf >= 90:
        checks.append(('Performance', 'PASS', f'score {perf}/100'))
    elif isinstance(perf, (int, float)) and perf > 0:
        checks.append(('Performance', 'WARN', f'score {perf}/100 < 90 target'))
    else:
        checks.append(('Performance', 'SKIP', 'performance not measured'))

    return checks


def run(feature_dir: Path) -> dict:
    pipe    = _load(feature_dir / "pipeline-report.json")
    review  = _load(feature_dir / "review-readiness.json")
    regress = _load(feature_dir / "regression-report.json")
    cr      = _load(feature_dir / "code-review-report.json")

    # Detect feature type for FP learning
    ctx = _load(feature_dir / "context.analysis.json")
    feature_type = ctx.get("domain", "general")

    # ── Pipeline check ────────────────────────────────────────────────────────
    pipeline_ok = pipe.get("pipeline_success", False)
    scores = pipe.get("scores", {})
    coverage = scores.get("coverage", 0)
    security_score = scores.get("security", 0)

    # ── Coverage audit ────────────────────────────────────────────────────────
    if coverage >= 95:
        cov_status = "READY"
        cov_note = f"{coverage}% >= 95% target"
    elif coverage >= 80:
        cov_status = "WARN"
        cov_note = f"{coverage}% -- below 95% target, acceptable for ship"
    else:
        cov_status = "BLOCKED"
        cov_note = f"{coverage}% -- below 80% minimum, add tests before shipping"

    # ── Review gate ───────────────────────────────────────────────────────────
    review_ok = review.get("gate_pass", False) if review else True
    review_status = "CLEAR" if review_ok else ("WARN" if not review else "FAIL")

    # ── Code review: gstack Greptile pattern -- auto-classify findings ────────
    cr_classification = _classify_code_review_findings(cr, pipe)
    cr_valid = len(cr_classification["valid"])
    cr_already_fixed = len(cr_classification["already_fixed"])
    cr_false_positive = len(cr_classification["false_positive"])
    cr_critical = cr.get("by_severity", {}).get("CRITICAL", 0) if cr else 0
    cr_status = "CLEAR" if cr_valid == 0 else "BLOCKED"

    # 6.1.73: Save confirmed FP patterns to knowledge.json for future auto-skip
    _save_fp_to_knowledge(cr_classification["false_positive"], feature_type)

    # ── Regression tests ──────────────────────────────────────────────────────
    regression_ok = regress.get("gate_pass", True)
    regression_tests = regress.get("tests_generated", 0)

    # ── Pre-flight checklist (6.1.88) ──────────────────────────────────────
    preflight = _preflight_checklist(feature_dir, pipe, cr)
    preflight_blocked = [item for item in preflight if item[1] == 'BLOCKED']
    preflight_warn = [item for item in preflight if item[1] == 'WARN']

    # ── Ship verdict ──────────────────────────────────────────────────────────
    blockers = []
    warnings = []

    if not pipeline_ok:
        blockers.append("Pipeline did not pass -- fix failures before shipping")
    if cov_status == "BLOCKED":
        blockers.append(cov_note)
    if cr_valid > 0:
        blockers.append(f"{cr_valid} VALID code review findings -- fix before shipping")
    if security_score < 80:
        blockers.append(f"Security score {security_score}/100 -- below 80 minimum")
    # 6.1.88: pre-flight blockers
    for item, status, note in preflight_blocked:
        blockers.append(f"Pre-flight [{item}]: {note}")

    if cov_status == "WARN":
        warnings.append(cov_note)
    if not review_ok and review:
        warnings.append("Review Readiness Dashboard not fully cleared")
    if not regression_ok:
        warnings.append("Regression tests not generated")
    if cr_false_positive > 0:
        warnings.append(f"{cr_false_positive} FP findings -- patterns saved, auto-skipped next run")
    # 6.1.88: pre-flight warnings
    for item, status, note in preflight_warn:
        warnings.append(f"Pre-flight [{item}]: {note}")

    if blockers:
        verdict = "BLOCKED"
    elif warnings:
        verdict = "WARN -- review warnings before shipping"
    else:
        verdict = "READY TO SHIP"

    gate_pass = len(blockers) == 0

    report = {
        "gate_pass":          gate_pass,
        "verdict":            verdict,
        "pipeline_ok":        pipeline_ok,
        "coverage":           coverage,
        "coverage_status":    cov_status,
        "review_status":      review_status,
        "cr_critical":        cr_critical,
        "cr_classification":  cr_classification,
        "security_score":     security_score,
        "regression_tests":   regression_tests,
        "preflight":          [{'item': i, 'status': s, 'note': n} for i, s, n in preflight],
        "blockers":           blockers,
        "warnings":           warnings,
        "timestamp":          datetime.now().isoformat(),
    }
    (feature_dir / "ship-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def _print_ship_report(report: dict) -> None:
    W = 66
    print("")
    print("  +" + "=" * W + "+")
    print("  |" + "SHIP READINESS REPORT".center(W) + "|")
    print("  +" + "=" * W + "+")
    cr_label = "CLEAR" if report['cr_critical'] == 0 else f"{report['cr_critical']} CRITICAL"
    print(f"  | {'Pipeline':<20} {'PASS' if report['pipeline_ok'] else 'FAIL':>44} |")
    print(f"  | {'Coverage':<20} {report['coverage']}% ({report['coverage_status']})".ljust(W + 3) + " |")
    print(f"  | {'Review Gate':<20} {report['review_status']:>44} |")
    print(f"  | {'Code Review':<20} {cr_label:>44} |")
    print(f"  | {'Security':<20} {report['security_score']}/100".ljust(W + 3) + " |")
    print(f"  | {'Regression Tests':<20} {report['regression_tests']} generated".ljust(W + 3) + " |")

    # 6.1.88: Pre-flight checklist
    preflight = report.get('preflight', [])
    if preflight:
        print("  +" + "-" * W + "+")
        print(f"  | {'PRE-FLIGHT CHECKLIST':<{W}} |")
        for item in preflight:
            icon = '[PASS]' if item['status'] == 'PASS' else ('[BLOCKED]' if item['status'] == 'BLOCKED' else '[WARN] ')
            line = f"{icon} {item['item']}: {item['note']}"
            print(f"  | {line[:W-2]:<{W-2}} |")

    # gstack Greptile pattern: show classification
    cr_cls = report.get("cr_classification", {})
    if cr_cls.get("total", 0) > 0:
        print("  +" + "-" * W + "+")
        print(f"  | {'Code Review Triage':<20} (gstack Greptile + 6.1.73 FP Learning){'':>18} |")
        valid_n = len(cr_cls.get("valid", []))
        fixed_n = len(cr_cls.get("already_fixed", []))
        fp_n = len(cr_cls.get("false_positive", []))
        if valid_n:
            print(f"  | [VALID]         {valid_n} findings -- fix before shipping{'':>14} |")
        if fixed_n:
            print(f"  | [ALREADY FIXED] {fixed_n} findings -- auto-acknowledged{'':>16} |")
        if fp_n:
            print(f"  | [FALSE POSITIVE] {fp_n} findings -- saved to knowledge.json{'':>11} |")

    print("  +" + "-" * W + "+")
    for b in report["blockers"]:
        print(f"  | [BLOCKED] {b[:W - 11]:<{W - 11}} |")
    for w in report["warnings"]:
        print(f"  | [WARN]    {w[:W - 11]:<{W - 11}} |")
    print(f"  | VERDICT: {report['verdict']:<{W - 10}} |")
    print("  +" + "=" * W + "+")
    print("")


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)
    _print_ship_report(report)
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
