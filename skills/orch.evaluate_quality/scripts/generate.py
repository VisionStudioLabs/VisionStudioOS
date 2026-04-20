#!/usr/bin/env python3
"""
orch.evaluate_quality -- CEO / Founder mode.
6.1.80: "10-star product hiding inside the request" pattern.
gstack /plan-ceo-review: Rethink the problem. Find the 10-star product.
Four scope modes: EXPANSION / SELECTIVE_EXPANSION / HOLD_SCOPE / REDUCTION.
Scope decisions are persisted. Visions can be promoted to docs/designs/.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent

# ── 10-star product patterns per domain ──────────────────────────────────────
# gstack: "What is the 10-star product hiding inside this request?"
_TEN_STAR_PATTERNS = {
    "ecommerce": {
        "surface_request": "product listing / cart / checkout",
        "ten_star": "A buying experience so good customers tell friends about it",
        "hidden_capabilities": [
            "Smart product discovery (search that understands intent, not just keywords)",
            "Social proof that feels authentic (real reviews, real photos, real context)",
            "Checkout that remembers everything (address, payment, preferences)",
            "Post-purchase experience (tracking, returns, reorder) as good as pre-purchase",
            "Personalization that gets smarter with every visit",
        ],
        "ceo_question": "If your best customer described this to a friend, what would they say?",
    },
    "payment": {
        "surface_request": "payment processing / billing",
        "ten_star": "Financial infrastructure so reliable it becomes invisible",
        "hidden_capabilities": [
            "Idempotency that makes double-charges impossible by design",
            "Reconciliation that accountants trust without manual verification",
            "Fraud detection that stops bad actors before they cost money",
            "Retry logic that recovers failed payments automatically",
            "Audit trail that satisfies compliance without extra work",
        ],
        "ceo_question": "What would make your CFO sleep better at night?",
    },
    "gaming": {
        "surface_request": "game mechanics / leaderboard / sessions",
        "ten_star": "A game world players choose over real life for a few hours",
        "hidden_capabilities": [
            "Matchmaking that creates fair, exciting games every time",
            "Progression that feels earned, not grinded",
            "Social layer that makes playing with friends effortless",
            "Anti-cheat that protects the experience without punishing honest players",
            "Spectator mode that makes watching as fun as playing",
        ],
        "ceo_question": "What makes a player come back the next day?",
    },
    "social_media": {
        "surface_request": "posts / feed / follows",
        "ten_star": "A place where people feel genuinely connected, not just engaged",
        "hidden_capabilities": [
            "Feed algorithm that surfaces content users are glad they saw",
            "Discovery that introduces people to ideas they did not know they needed",
            "Notifications that feel helpful, not manipulative",
            "Privacy controls that users actually understand and trust",
            "Creator tools that make sharing feel effortless and rewarding",
        ],
        "ceo_question": "What would make users feel good about the time they spent here?",
    },
    "general": {
        "surface_request": "the stated feature",
        "ten_star": "A tool so good users recommend it without being asked",
        "hidden_capabilities": [
            "Onboarding that gets users to value in under 5 minutes",
            "Core workflow so smooth it becomes muscle memory",
            "Error states that help users recover, not just report failure",
            "Performance so fast it feels instant",
            "Documentation users actually read because it is that good",
        ],
        "ceo_question": "What would make a user say 'I cannot imagine working without this'?",
    },
}

# ── Scope mode definitions ────────────────────────────────────────────────────
_SCOPE_MODES = {
    "EXPANSION": {
        "label": "SCOPE EXPANSION",
        "description": "Dream big. Propose the ambitious version.",
        "action": "expand",
    },
    "SELECTIVE_EXPANSION": {
        "label": "SELECTIVE EXPANSION",
        "description": "Hold current scope as baseline. Surface opportunities one by one.",
        "action": "surface_opportunities",
    },
    "HOLD_SCOPE": {
        "label": "HOLD SCOPE",
        "description": "Maximum rigor on existing plan. No expansions.",
        "action": "rigor_only",
    },
    "REDUCTION": {
        "label": "SCOPE REDUCTION",
        "description": "Find the minimum viable version. Cut everything else.",
        "action": "reduce",
    },
}


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _detect_domain(content: str, feature_dir: Path) -> str:
    name = feature_dir.name.lower()
    if any(k in name for k in ["ecom", "shop"]): return "ecommerce"
    if any(k in name for k in ["payment", "pay", "fin"]): return "payment"
    if any(k in name for k in ["game", "gaming"]): return "gaming"
    if any(k in name for k in ["social", "sns"]): return "social_media"
    lower = content.lower()
    scores = {
        "ecommerce": sum(1 for k in ["cart", "checkout", "product", "order"] if k in lower),
        "payment":   sum(1 for k in ["payment", "stripe", "billing", "charge"] if k in lower),
        "gaming":    sum(1 for k in ["game", "player", "session", "leaderboard"] if k in lower),
        "social_media": sum(1 for k in ["post", "feed", "follow", "like"] if k in lower),
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


def _find_10star_product(content: str, domain: str, title: str) -> dict:
    """gstack /plan-ceo-review: find the 10-star product hiding inside the request."""
    pattern = _TEN_STAR_PATTERNS.get(domain, _TEN_STAR_PATTERNS["general"])

    # Extract what was actually requested (first 3 requirements)
    req_lines = []
    in_req = False
    for line in content.splitlines():
        if re.search(r'^#+\s*(requirements?|goals?|features?)', line, re.IGNORECASE):
            in_req = True
            continue
        if in_req and line.startswith('#'):
            break
        if in_req and line.strip().startswith('-'):
            req_lines.append(line.strip()[1:].strip())
            if len(req_lines) >= 3:
                break

    surface = req_lines[0] if req_lines else pattern["surface_request"]

    # Detect if PRD is thinking too small (< 3 requirements = likely too narrow)
    all_reqs = [l for l in content.splitlines() if l.strip().startswith('-')]
    scope_signal = "NARROW" if len(all_reqs) < 4 else ("BROAD" if len(all_reqs) > 12 else "OK")

    return {
        "surface_request": surface,
        "ten_star_vision": pattern["ten_star"],
        "hidden_capabilities": pattern["hidden_capabilities"],
        "ceo_question": pattern["ceo_question"],
        "scope_signal": scope_signal,
        "req_count": len(all_reqs),
    }


def _apply_scope_mode(prd_path: Path, mode: str, ten_star: dict) -> str:
    """Apply scope mode to PRD. Returns what was changed."""
    if not prd_path.exists():
        return "PRD not found -- cannot apply scope mode"

    content = prd_path.read_text(encoding="utf-8", errors="replace")
    mode_def = _SCOPE_MODES.get(mode, _SCOPE_MODES["HOLD_SCOPE"])
    changes = []

    if mode == "EXPANSION":
        # Add 10-star capabilities as P2 requirements if not present
        caps_to_add = []
        for cap in ten_star["hidden_capabilities"][:3]:
            if cap[:30].lower() not in content.lower():
                caps_to_add.append(cap)
        if caps_to_add:
            expansion_block = "\n\n### CEO Expansion (10-star vision)\n"
            for cap in caps_to_add:
                expansion_block += f"- [ ] {cap}\n"
            content = content.rstrip() + expansion_block
            prd_path.write_text(content, encoding="utf-8")
            changes.append(f"Added {len(caps_to_add)} 10-star capabilities to PRD")

    elif mode == "REDUCTION":
        # Add a MINIMUM VIABLE section
        if "minimum viable" not in content.lower():
            mvp_block = "\n\n### Minimum Viable Scope (CEO Reduction)\n"
            mvp_block += f"- Focus: {ten_star['surface_request']}\n"
            mvp_block += "- Cut: everything not needed for first user to get value\n"
            mvp_block += "- Ship criteria: one user can complete core workflow end-to-end\n"
            content = content.rstrip() + mvp_block
            prd_path.write_text(content, encoding="utf-8")
            changes.append("Added Minimum Viable Scope section to PRD")

    elif mode == "HOLD_SCOPE":
        changes.append("Scope held -- no additions. Rigor mode: focus on quality of existing plan.")

    elif mode == "SELECTIVE_EXPANSION":
        changes.append("Selective mode -- opportunities surfaced below. Cherry-pick what is worth doing.")

    return "; ".join(changes) if changes else "No PRD changes (scope mode applied)"


def _evaluate_prd_quality(content: str) -> dict:
    """Evaluate PRD quality for CEO review."""
    score = 0
    issues = []

    # Required sections
    sections = {
        "title": bool(re.search(r'^#\s+\w', content, re.MULTILINE)),
        "purpose": bool(re.search(r'purpose|why|problem', content, re.IGNORECASE)),
        "requirements": bool(re.search(r'requirement|feature|goal', content, re.IGNORECASE)),
        "success_criteria": bool(re.search(r'success|metric|measure|kpi', content, re.IGNORECASE)),
    }
    for sec, present in sections.items():
        if present:
            score += 20
        else:
            issues.append(f"Missing section: {sec}")

    # Quality signals
    has_measurable = bool(re.search(r'\d+%|\d+ms|\d+s|\d+ users', content))
    if has_measurable:
        score += 10
    else:
        issues.append("No measurable success criteria (add numbers)")

    has_persona = bool(re.search(r'user|customer|persona|who', content, re.IGNORECASE))
    if has_persona:
        score += 10
    else:
        issues.append("No user persona defined")

    return {"score": min(score, 100), "issues": issues, "sections": sections}


def run(feature_dir: Path, scope_mode: str = "SELECTIVE_EXPANSION") -> dict:
    prd_file = feature_dir / "feature.spec.md"
    content = prd_file.read_text(encoding="utf-8", errors="replace") if prd_file.exists() else ""
    title = feature_dir.name.replace("-", " ").replace("_", " ").title()

    domain = _detect_domain(content, feature_dir)

    # gstack /plan-ceo-review: find the 10-star product
    ten_star = _find_10star_product(content, domain, title)

    # Evaluate PRD quality
    prd_quality = _evaluate_prd_quality(content)

    # Apply scope mode to PRD
    scope_changes = _apply_scope_mode(prd_file, scope_mode, ten_star)

    # Persist vision to docs/designs/ if score is high
    vision_promoted = False
    if prd_quality["score"] >= 80:
        designs_dir = ROOT / "docs" / "designs"
        designs_dir.mkdir(parents=True, exist_ok=True)
        vision_file = designs_dir / f"{feature_dir.name}-vision.md"
        vision_content = f"# {title} — CEO Vision\n\n"
        vision_content += f"**10-star vision:** {ten_star['ten_star_vision']}\n\n"
        vision_content += f"**CEO question:** {ten_star['ceo_question']}\n\n"
        vision_content += "## Hidden Capabilities\n\n"
        for cap in ten_star["hidden_capabilities"]:
            vision_content += f"- {cap}\n"
        vision_content += f"\n**Generated:** {datetime.now().strftime('%Y-%m-%d')}\n"
        vision_file.write_text(vision_content, encoding="utf-8")
        vision_promoted = True

    gate_pass = prd_quality["score"] >= 60
    overall_score = prd_quality["score"]

    report = {
        "gate_pass":        gate_pass,
        "score":            overall_score,
        "domain":           domain,
        "scope_mode":       scope_mode,
        "scope_changes":    scope_changes,
        "ten_star_vision":  ten_star["ten_star_vision"],
        "ceo_question":     ten_star["ceo_question"],
        "hidden_capabilities": ten_star["hidden_capabilities"],
        "scope_signal":     ten_star["scope_signal"],
        "prd_issues":       prd_quality["issues"],
        "vision_promoted":  vision_promoted,
        "timestamp":        datetime.now().isoformat(),
    }
    (feature_dir / "quality-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    scope_mode = sys.argv[2] if len(sys.argv) > 2 else "SELECTIVE_EXPANSION"

    report = run(feature_dir, scope_mode)

    W = 66
    print("")
    print("  +" + "=" * W + "+")
    print("  |" + "CEO REVIEW -- 10-Star Product Analysis".center(W) + "|")
    print("  +" + "=" * W + "+")
    print(f"  | {'Domain':<20} {report['domain']:>44} |")
    print(f"  | {'PRD Score':<20} {report['score']}/100{'':<40} |")
    print(f"  | {'Scope Mode':<20} {report['scope_mode']:>44} |")
    print(f"  | {'Scope Signal':<20} {report['scope_signal']:>44} |")
    print("  +" + "-" * W + "+")
    print(f"  | [10-STAR VISION]{'':>49} |")
    vision = report['ten_star_vision']
    print(f"  | {vision[:W-2]:<{W-2}} |")
    print("  +" + "-" * W + "+")
    print(f"  | [CEO QUESTION]{'':>51} |")
    q = report['ceo_question']
    print(f"  | {q[:W-2]:<{W-2}} |")
    print("  +" + "-" * W + "+")
    print(f"  | [HIDDEN CAPABILITIES -- what you might be building]{'':>14} |")
    for cap in report["hidden_capabilities"][:3]:
        print(f"  | - {cap[:W-4]:<{W-4}} |")
    print("  +" + "-" * W + "+")
    if report["prd_issues"]:
        for issue in report["prd_issues"][:3]:
            print(f"  | [ISSUE] {issue[:W-9]:<{W-9}} |")
    if report["scope_changes"]:
        print(f"  | [SCOPE] {report['scope_changes'][:W-9]:<{W-9}} |")
    if report["vision_promoted"]:
        print(f"  | [VISION] Promoted to docs/designs/{'':>30} |")
    gate = "PASS" if report["gate_pass"] else "FAIL"
    print(f"  | VERDICT: {gate:<{W-10}} |")
    print("  +" + "=" * W + "+")
    print("")

    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
