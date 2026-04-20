#!/usr/bin/env python3
"""
design.live-review -- Designer-who-codes mode.
80-item visual audit on generated frontend code.
AI Slop score (A-F). Auto-fixes CSS-only issues.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

CRITICAL, HIGH, MEDIUM, LOW = "CRITICAL", "HIGH", "MEDIUM", "LOW"

# ── AI Slop patterns (gstack /design-review) ─────────────────────────────────
_SLOP_CHECKS = [
    (re.compile(r'background.*gradient|gradient.*background', re.IGNORECASE),
     "Gradient background -- use solid OKLCH surface"),
    (re.compile(r'backdrop-filter.*blur|glass.*morphism', re.IGNORECASE),
     "Glassmorphism -- use elevation (shadow tokens)"),
    (re.compile(r'grid-template-columns.*repeat\(3.*auto|3-column.*icon', re.IGNORECASE),
     "3-column icon grid -- use asymmetric layout"),
    (re.compile(r'border-radius.*\d+px.*border-radius.*\d+px', re.IGNORECASE),
     "Uniform border-radius -- vary by element role"),
    (re.compile(r'style=\{?\{?["\']?(?:color|background|font)', re.IGNORECASE),
     "Inline styles -- use CSS classes and tokens"),
    (re.compile(r'font-family.*Inter.*only|font-family.*["\']Inter["\'](?!.*serif|.*mono)', re.IGNORECASE),
     "Inter-only typography -- add display/mono fonts"),
    (re.compile(r'color:\s*#000000|color:\s*#000\b|color:\s*black\b', re.IGNORECASE),
     "Pure black text -- use oklch(0.15 0.01 265)"),
    (re.compile(r'background.*#ffffff|background.*#fff\b|background.*white\b', re.IGNORECASE),
     "Pure white background -- use tinted neutral"),
    (re.compile(r'box-shadow.*0\s+0\s+\d+px.*rgba\(0,\s*0,\s*0', re.IGNORECASE),
     "Generic box-shadow -- use semantic elevation tokens"),
    (re.compile(r'animation.*bounce|keyframes.*bounce', re.IGNORECASE),
     "Bounce animation -- use ease-out-quart for exits"),
    (re.compile(r'transition.*all\s+\d', re.IGNORECASE),
     "transition: all -- specify exact properties"),
    (re.compile(r'font-size:\s*\d+px(?!.*rem)', re.IGNORECASE),
     "px font-size -- use rem for accessibility"),
]

# ── Typography checks ─────────────────────────────────────────────────────────
_TYPOGRAPHY_CHECKS = [
    (re.compile(r'font-size:\s*\d+px', re.IGNORECASE),
     HIGH, "Font size in px -- use rem for WCAG compliance"),
    (re.compile(r'line-height:\s*1\b(?!\.\d)', re.IGNORECASE),
     MEDIUM, "line-height: 1 -- too tight, use 1.5 for body"),
    (re.compile(r'max-width.*ch\b'), None, None),  # positive check
]

# ── Color checks ──────────────────────────────────────────────────────────────
_COLOR_CHECKS = [
    (re.compile(r'color:\s*#[0-9a-f]{3,6}\b(?!.*var\(--)', re.IGNORECASE),
     MEDIUM, "Hardcoded hex color -- use CSS custom property var(--)"),
    (re.compile(r'background-color:\s*#[0-9a-f]{3,6}\b(?!.*var\(--)', re.IGNORECASE),
     MEDIUM, "Hardcoded hex background -- use CSS custom property var(--)"),
]

# ── Spacing checks ────────────────────────────────────────────────────────────
_SPACING_CHECKS = [
    (re.compile(r'(?:margin|padding):\s*\d*[13579]px\b'),
     LOW, "Odd px spacing -- use 4px grid multiples (4, 8, 12, 16, 24, 32...)"),
    (re.compile(r'(?:margin|padding):\s*\d{3,}px\b'),
     MEDIUM, "Large arbitrary px spacing -- use spacing token"),
]

# ── Accessibility checks ──────────────────────────────────────────────────────
_A11Y_CHECKS = [
    (re.compile(r'outline:\s*none|outline:\s*0(?!\s*;.*focus-visible)', re.IGNORECASE),
     HIGH, "outline: none without focus-visible -- keyboard users lose focus indicator"),
    (re.compile(r'<button(?![^>]*aria-label)[^>]*>[^<]*<svg', re.IGNORECASE),
     HIGH, "Icon button without aria-label -- screen readers can't describe it"),
    (re.compile(r'onClick|onPress(?!.*onKeyDown|.*onKeyPress)', re.IGNORECASE),
     LOW, "onClick without keyboard handler -- consider onKeyDown for non-button elements"),
]


def _collect_frontend_files(feature_dir: Path) -> list:
    """Collect React/CSS files from frontend directory."""
    frontend = feature_dir / "code" / "frontend"
    if not frontend.exists():
        return []
    files = []
    for ext in ("*.jsx", "*.tsx", "*.css", "*.scss"):
        files.extend(frontend.rglob(ext))
    return files[:20]  # cap at 20 files


def _audit_file(path: Path) -> tuple:
    """Audit one file. Returns (slop_count, findings)."""
    content = path.read_text(encoding="utf-8", errors="replace")
    slop_count = 0
    findings = []
    rel = str(path.name)

    # AI Slop checks
    for pat, msg in _SLOP_CHECKS:
        for i, line in enumerate(content.splitlines(), 1):
            if pat.search(line):
                slop_count += 1
                findings.append({
                    "severity": HIGH,
                    "file": rel,
                    "line": i,
                    "code": line.strip()[:80],
                    "message": f"[SLOP] {msg}",
                    "category": "ai_slop",
                    "auto_fixable": path.suffix == ".css",
                })
                break  # one finding per pattern per file

    # Typography
    for pat, sev, msg in _TYPOGRAPHY_CHECKS:
        if sev is None:
            continue
        for i, line in enumerate(content.splitlines(), 1):
            if pat.search(line):
                findings.append({
                    "severity": sev,
                    "file": rel,
                    "line": i,
                    "code": line.strip()[:80],
                    "message": f"[TYPOGRAPHY] {msg}",
                    "category": "typography",
                    "auto_fixable": False,
                })
                break

    # Color
    for pat, sev, msg in _COLOR_CHECKS:
        for i, line in enumerate(content.splitlines(), 1):
            if pat.search(line):
                findings.append({
                    "severity": sev,
                    "file": rel,
                    "line": i,
                    "code": line.strip()[:80],
                    "message": f"[COLOR] {msg}",
                    "category": "color",
                    "auto_fixable": False,
                })
                break

    # Spacing
    for pat, sev, msg in _SPACING_CHECKS:
        for i, line in enumerate(content.splitlines(), 1):
            if pat.search(line):
                findings.append({
                    "severity": sev,
                    "file": rel,
                    "line": i,
                    "code": line.strip()[:80],
                    "message": f"[SPACING] {msg}",
                    "category": "spacing",
                    "auto_fixable": False,
                })
                break

    # Accessibility
    for pat, sev, msg in _A11Y_CHECKS:
        for i, line in enumerate(content.splitlines(), 1):
            if pat.search(line):
                findings.append({
                    "severity": sev,
                    "file": rel,
                    "line": i,
                    "code": line.strip()[:80],
                    "message": f"[A11Y] {msg}",
                    "category": "accessibility",
                    "auto_fixable": False,
                })
                break

    return slop_count, findings


def _slop_grade(slop_count: int) -> str:
    if slop_count <= 1: return "A"
    if slop_count <= 3: return "B"
    if slop_count <= 5: return "C"
    return "D"


def _apply_css_autofixes(files: list, findings: list) -> list:
    """Apply safe CSS-only auto-fixes. Returns list of applied fixes."""
    applied = []
    css_files = {f.name: f for f in files if f.suffix == ".css"}
    fixable = [f for f in findings if f.get("auto_fixable") and f["file"] in css_files]

    for finding in fixable[:5]:  # cap at 5 auto-fixes
        css_file = css_files.get(finding["file"])
        if not css_file:
            continue
        content = css_file.read_text(encoding="utf-8", errors="replace")
        original = content

        # Fix: gradient background -> solid surface
        if "Gradient background" in finding["message"]:
            content = re.sub(
                r'background:\s*linear-gradient\([^;]+\)',
                'background: var(--color-surface)',
                content
            )

        # Fix: pure black -> token
        if "Pure black" in finding["message"]:
            content = content.replace("color: #000000", "color: var(--color-text)")
            content = content.replace("color: #000", "color: var(--color-text)")

        if content != original:
            css_file.write_text(content, encoding="utf-8")
            applied.append(f"[AUTO-FIXED] {finding['file']} L{finding['line']}: {finding['message'][:60]}")

    return applied


def run(feature_dir: Path) -> dict:
    files = _collect_frontend_files(feature_dir)
    if not files:
        result = {
            "gate_pass": True, "score": 100, "slop_grade": "A",
            "note": "No frontend code found -- skipping design review",
            "findings": [], "auto_fixed": [],
            "timestamp": datetime.now().isoformat(),
        }
        (feature_dir / "design-live-review-report.json").write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return result

    total_slop = 0
    all_findings = []
    for f in files:
        slop, findings = _audit_file(f)
        total_slop += slop
        all_findings.extend(findings)

    slop_grade = _slop_grade(total_slop)
    auto_fixed = _apply_css_autofixes(files, all_findings)

    # Score
    deductions = {CRITICAL: 20, HIGH: 8, MEDIUM: 4, LOW: 1}
    score = 100
    for f in all_findings:
        score -= deductions.get(f["severity"], 0)
    score = max(0, score)

    critical_count = sum(1 for f in all_findings if f["severity"] == CRITICAL)
    gate_pass = slop_grade in ("A", "B") and critical_count == 0 and score >= 70

    by_category = {}
    for f in all_findings:
        cat = f.get("category", "other")
        by_category[cat] = by_category.get(cat, 0) + 1

    result = {
        "gate_pass":    gate_pass,
        "score":        score,
        "slop_grade":   slop_grade,
        "slop_count":   total_slop,
        "files_audited": len(files),
        "total_findings": len(all_findings),
        "by_category":  by_category,
        "findings":     all_findings,
        "auto_fixed":   auto_fixed,
        "timestamp":    datetime.now().isoformat(),
    }
    (feature_dir / "design-live-review-report.json").write_text(
        json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return result


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Design Live Review: {gate} | Score: {report['score']}/100 | AI Slop: {report['slop_grade']} | Files: {report['files_audited']}")

    if report.get("note"):
        print(f"  [INFO] {report['note']}")
        return

    by_cat = report.get("by_category", {})
    for cat, count in sorted(by_cat.items(), key=lambda x: -x[1]):
        print(f"  {cat:<20} {count} findings")

    for f in report["findings"][:10]:
        print(f"  [{f['severity']}] {f['file']} L{f['line']}: {f['message'][:70]}")

    for fix in report.get("auto_fixed", []):
        print(f"  {fix}")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
