#!/usr/bin/env python3
"""
design.plan-review — 7-pass design review of feature.spec.md
Runs before pipeline Stage 5. Catches UI state gaps and AI slop early.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# AI slop patterns to detect in PRD text
_SLOP_PATTERNS = [
    (r'gradient', "gradient hero/background"),
    (r'glassmorphism', "glassmorphism effect"),
    (r'3.column.*icon|icon.*grid.*3', "3-column icon grid"),
    (r'clean.*modern|modern.*clean', "generic 'clean modern' description"),
    (r'hero.*section.*gradient|gradient.*hero', "gradient hero section"),
    (r'\binter\b(?!face|nal|action)', "Inter-only typography"),
    (r'card.*shadow.*everywhere|shadow.*all.*card', "uniform shadow on all cards"),
    (r'pure.?white.*background|background.*#fff{3,}', "pure white background"),
    (r'pure.?black.*text|color.*#000{3,}', "pure black text"),
    (r'border.?radius.*uniform|uniform.*border.?radius', "uniform border radius"),
    (r'sans.?serif.*only|only.*sans.?serif', "sans-serif only typography"),
    (r'inline.*style|style=.*color', "inline styles in descriptions"),
]

# UI state categories every interactive feature should cover
_UI_STATES = ["loading", "empty", "error", "success", "disabled"]


def _read_prd(feature_dir: Path) -> str:
    prd = feature_dir / "feature.spec.md"
    if not prd.exists():
        return ""
    return prd.read_text(encoding="utf-8", errors="replace")


def _count_features(content: str) -> int:
    """Estimate interactive feature count from requirements section."""
    req_section = re.search(
        r'##.*requirements.*?\n(.*?)(?=\n##|\Z)', content,
        re.IGNORECASE | re.DOTALL
    )
    if not req_section:
        return 3  # default assumption
    items = re.findall(r'^\s*[-*\[]', req_section.group(1), re.MULTILINE)
    return max(1, len(items))


def pass_info_arch(content: str) -> tuple:
    """Pass 1: Information architecture — content hierarchy per screen."""
    score = 5  # baseline
    lower = content.lower()
    if re.search(r'primary.*content|content.*hierarchy|main.*section', lower):
        score += 2
    if re.search(r'secondary.*content|supporting.*info', lower):
        score += 1
    if re.search(r'screen|page|view|dashboard|list.*detail', lower):
        score += 1
    if re.search(r'navigation|nav|sidebar|header|footer', lower):
        score += 1
    score = min(score, 10)
    issues = []
    if score < 7:
        issues.append("No content hierarchy defined per screen")
    if not re.search(r'screen|page|view', lower):
        issues.append("No screen/page/view definitions found in PRD")
    return score, issues


def pass_interaction_states(content: str) -> tuple:
    """Pass 2: Interaction state coverage — loading/empty/error/success/disabled."""
    lower = content.lower()
    found_states = [s for s in _UI_STATES if s in lower]
    feature_count = _count_features(content)
    expected = feature_count * len(_UI_STATES)
    coverage = len(found_states) / len(_UI_STATES)  # 0.0-1.0
    score = round(coverage * 10)
    issues = []
    missing = [s for s in _UI_STATES if s not in found_states]
    if missing:
        issues.append(f"Missing UI states: {', '.join(missing)}")
    if feature_count > 2 and len(found_states) < 3:
        issues.append(
            f"PRD has ~{feature_count} features but only {len(found_states)}/{len(_UI_STATES)} "
            f"states specified (expected {expected} total)"
        )
    return score, issues


def pass_user_journey(content: str) -> tuple:
    """Pass 3: User journey completeness — entry/core/exit flow."""
    lower = content.lower()
    score = 4
    if re.search(r'user.*stor|as a.*i want|persona', lower):
        score += 2
    if re.search(r'onboard|sign.?up|first.*use|entry', lower):
        score += 1
    if re.search(r'flow|journey|step|sequence', lower):
        score += 1
    if re.search(r'success.*state|completion|done|finish', lower):
        score += 1
    if re.search(r'error.*recover|retry|fallback', lower):
        score += 1
    score = min(score, 10)
    issues = []
    if not re.search(r'user.*stor|as a.*i want', lower):
        issues.append("No user stories found — entry/exit flows undefined")
    if not re.search(r'error.*recover|retry|fallback', lower):
        issues.append("No error recovery flow specified")
    return score, issues


def pass_ai_slop(content: str) -> tuple:
    """Pass 4: AI slop detection — generic patterns that signal low-effort design."""
    lower = content.lower()
    found_slop = []
    for pattern, label in _SLOP_PATTERNS:
        if re.search(pattern, lower):
            found_slop.append(label)
    score = max(0, 10 - len(found_slop) * 2)
    issues = [f"AI slop pattern: {s}" for s in found_slop]
    return score, issues


def pass_design_system(content: str) -> tuple:
    """Pass 5: Design system alignment — tokens, components, spacing."""
    lower = content.lower()
    score = 4
    if re.search(r'design.*token|token.*design|css.*var|--[a-z]', lower):
        score += 2
    if re.search(r'component|button|input|card|modal|form', lower):
        score += 1
    if re.search(r'spacing|padding|margin|gap|grid', lower):
        score += 1
    if re.search(r'color.*palette|palette|brand.*color|oklch|hsl', lower):
        score += 1
    if re.search(r'typography|font|typeface|heading.*scale', lower):
        score += 1
    score = min(score, 10)
    issues = []
    if not re.search(r'design.*token|component', lower):
        issues.append("No design tokens or component references in PRD")
    return score, issues


def pass_responsive_a11y(content: str) -> tuple:
    """Pass 6: Responsive design and accessibility."""
    lower = content.lower()
    score = 3
    if re.search(r'mobile|responsive|breakpoint|viewport', lower):
        score += 2
    if re.search(r'wcag|accessibility|a11y|aria|screen.*reader', lower):
        score += 2
    if re.search(r'touch.*target|44px|tap.*area', lower):
        score += 1
    if re.search(r'keyboard.*nav|focus.*visible|tab.*order', lower):
        score += 1
    if re.search(r'contrast.*ratio|color.*contrast', lower):
        score += 1
    score = min(score, 10)
    issues = []
    if not re.search(r'mobile|responsive', lower):
        issues.append("No mobile/responsive requirements specified")
    if not re.search(r'wcag|accessibility|a11y', lower):
        issues.append("No accessibility requirements (WCAG) specified")
    return score, issues


def pass_unresolved(content: str) -> tuple:
    """Pass 7: Unresolved design decisions that block implementation."""
    lower = content.lower()
    # Look for TBD / TODO / placeholder markers
    tbd_count = len(re.findall(r'\btbd\b|\btodo\b|\bplaceholder\b|\bfixme\b|\bxxx\b', lower))
    # Look for vague descriptions
    vague_count = len(re.findall(
        r'nice.*look|look.*nice|clean.*ui|modern.*design|simple.*interface|'
        r'intuitive|user.?friendly|beautiful|elegant',
        lower
    ))
    score = max(0, 10 - tbd_count * 2 - vague_count)
    issues = []
    if tbd_count:
        issues.append(f"{tbd_count} TBD/TODO markers found — unresolved design decisions")
    if vague_count:
        issues.append(f"{vague_count} vague UI descriptions (nice/clean/modern) — specify concretely")
    return score, issues


_PASSES = [
    ("info-arch",          pass_info_arch),
    ("interaction-states", pass_interaction_states),
    ("user-journey",       pass_user_journey),
    ("ai-slop",            pass_ai_slop),
    ("design-system",      pass_design_system),
    ("responsive-a11y",    pass_responsive_a11y),
    ("unresolved",         pass_unresolved),
]


def run(feature_dir: Path) -> dict:
    content = _read_prd(feature_dir)
    if not content:
        return {"gate_pass": False, "score": 0, "error": "feature.spec.md not found",
                "timestamp": datetime.now().isoformat()}

    results = {}
    all_issues = []
    for name, fn in _PASSES:
        score, issues = fn(content)
        results[name] = {"score": score, "issues": issues}
        all_issues.extend(issues)

    scores = [v["score"] for v in results.values()]
    avg = round(sum(scores) / len(scores), 1)
    gate_pass = all(s >= 6 for s in scores)

    report = {
        "gate_pass": gate_pass,
        "score": avg,
        "passes": results,
        "total_issues": len(all_issues),
        "timestamp": datetime.now().isoformat(),
    }
    out = feature_dir / "design.plan-review.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    if "error" in report:
        print(f"[ERROR] {report['error']}")
        sys.exit(1)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Design Plan Review: {gate} | Avg Score: {report['score']}/10")
    print("")
    for name, data in report["passes"].items():
        s = data["score"]
        bar = "#" * s + "." * (10 - s)
        status = "OK" if s >= 6 else "!!"
        print(f"  [{status}] {name:<22} {bar} {s}/10")
        for issue in data["issues"]:
            print(f"       [ISSUE] {issue}")
    print("")
    print(f"  Total issues: {report['total_issues']}")
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
