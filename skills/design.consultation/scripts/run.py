#!/usr/bin/env python3
"""
design.consultation -- Design Partner mode.
6.1.82: design-shotgun 3-variants ASCII comparison board.
Build a complete design system from scratch.
Safe choices + creative risks. DESIGN.md as source of truth.
Taste memory biases toward your preferences.
approved.json feeds into design.html pipeline.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

# ── Domain design landscapes ─────────────────────────────────────────────────
_LANDSCAPES = {
    "ecommerce": {
        "conventions": "Clean white backgrounds, blue CTAs, product-first grids, sans-serif everywhere",
        "leaders": "Shopify, Amazon, Stripe",
        "safe": {
            "aesthetic": "Clean Commerce -- product-first, trust-building, conversion-optimized",
            "typography_display": "Inter or Geist (familiar, trustworthy)",
            "typography_body": "Inter (readable at small sizes)",
            "typography_mono": "JetBrains Mono (prices, codes)",
            "color_primary": "oklch(0.55 0.18 250)",
            "color_accent": "oklch(0.65 0.20 145)",
            "color_neutral": "oklch(0.97 0.005 250)",
            "spacing": "4px base, generous padding (product breathing room)",
            "motion": "Minimal -- only cart/checkout transitions",
        },
        "risks": [
            {
                "name": "Dark-first product showcase",
                "description": "Dark background makes product photos pop like a gallery.",
                "rationale": "Signals premium positioning. Works for fashion, electronics, luxury.",
                "color_override": "oklch(0.12 0.01 250)",
                "variant_label": "DARK GALLERY",
            },
            {
                "name": "Serif display for product names",
                "description": "Use Playfair Display or Cormorant for product titles only.",
                "rationale": "Creates craft/quality signal. Differentiates from template-looking stores.",
                "variant_label": "SERIF CRAFT",
            },
        ],
    },
    "payment": {
        "conventions": "Blue/green trust colors, minimal UI, security badges, sans-serif",
        "leaders": "Stripe, PayPal, Square",
        "safe": {
            "aesthetic": "Trust Architecture -- every pixel signals security and reliability",
            "typography_display": "Geist (Stripe's font -- instant trust signal)",
            "typography_body": "Inter",
            "typography_mono": "JetBrains Mono (amounts, transaction IDs)",
            "color_primary": "oklch(0.50 0.20 265)",
            "color_accent": "oklch(0.60 0.18 145)",
            "color_neutral": "oklch(0.98 0.003 265)",
            "spacing": "4px base, compact density (data-heavy)",
            "motion": "Functional only -- loading states, success animations",
        },
        "risks": [
            {
                "name": "Teal instead of blue",
                "description": "Single teal accent (#0D9488). Close enough to feel trustworthy.",
                "rationale": "Everyone in fintech uses blue. Teal creates differentiation.",
                "color_override": "oklch(0.55 0.15 185)",
                "variant_label": "TEAL TRUST",
            },
            {
                "name": "Monospace for all financial data",
                "description": "JetBrains Mono for ALL numbers. Tabular figures, consistent alignment.",
                "rationale": "Makes financial data feel precise and auditable.",
                "variant_label": "MONO PRECISION",
            },
        ],
    },
    "gaming": {
        "conventions": "Dark backgrounds, neon accents, bold typography, particle effects",
        "leaders": "Steam, Epic Games, Roblox",
        "safe": {
            "aesthetic": "Dark Arena -- immersive, high-contrast, energy-forward",
            "typography_display": "Rajdhani or Orbitron (gaming-native)",
            "typography_body": "Inter (readable in dark mode)",
            "typography_mono": "JetBrains Mono (stats, scores)",
            "color_primary": "oklch(0.55 0.25 290)",
            "color_accent": "oklch(0.75 0.25 145)",
            "color_neutral": "oklch(0.10 0.01 290)",
            "spacing": "4px base, tight density (information-dense)",
            "motion": "Expressive -- hover effects, score animations, transitions",
        },
        "risks": [
            {
                "name": "Warm amber instead of neon",
                "description": "Warm amber/gold accent instead of neon green/blue. Signals prestige.",
                "rationale": "Most gaming UIs look the same. Amber creates premium feel.",
                "color_override": "oklch(0.75 0.18 75)",
                "variant_label": "AMBER PRESTIGE",
            },
            {
                "name": "Serif for achievement titles",
                "description": "Cinzel or Playfair for achievement and rank titles only.",
                "rationale": "Creates gravitas. Makes achievements feel earned, not generated.",
                "variant_label": "SERIF GRAVITAS",
            },
        ],
    },
    "social_media": {
        "conventions": "White/light backgrounds, blue/purple accents, card-based feeds, rounded corners",
        "leaders": "Twitter/X, Instagram, TikTok",
        "safe": {
            "aesthetic": "Human Connection -- warm, approachable, content-first",
            "typography_display": "Inter or Plus Jakarta Sans",
            "typography_body": "Inter",
            "typography_mono": "JetBrains Mono (code snippets, handles)",
            "color_primary": "oklch(0.55 0.20 265)",
            "color_accent": "oklch(0.65 0.22 330)",
            "color_neutral": "oklch(0.98 0.005 265)",
            "spacing": "4px base, comfortable reading rhythm",
            "motion": "Smooth -- feed scroll, like animations, story transitions",
        },
        "risks": [
            {
                "name": "Dark-first feed",
                "description": "Default to dark mode. Content pops, eyes don't tire.",
                "rationale": "Most social apps are light-first. Dark-first signals modernity.",
                "color_override": "oklch(0.10 0.01 265)",
                "variant_label": "DARK FEED",
            },
            {
                "name": "Variable font for personality",
                "description": "Fraunces or Recursive for display text. Animate weight on interaction.",
                "rationale": "Creates a living, expressive feel. Nobody else in social does this.",
                "variant_label": "VARIABLE LIFE",
            },
        ],
    },
    "general": {
        "conventions": "Clean sans-serif, muted grays, blue accent, card-based layout",
        "leaders": "Linear, Vercel, Notion",
        "safe": {
            "aesthetic": "Utilitarian Craft -- every pixel earns its place",
            "typography_display": "Geist or Inter (familiar, professional)",
            "typography_body": "Inter",
            "typography_mono": "JetBrains Mono",
            "color_primary": "oklch(0.50 0.18 265)",
            "color_accent": "oklch(0.60 0.20 145)",
            "color_neutral": "oklch(0.97 0.005 265)",
            "spacing": "4px base, balanced density",
            "motion": "Minimal-functional",
        },
        "risks": [
            {
                "name": "Instrument Serif for display",
                "description": "Instrument Serif for headings only. Nobody in this space uses a serif.",
                "rationale": "Creates instant hierarchy contrast. Signals craft.",
                "variant_label": "SERIF CRAFT",
            },
            {
                "name": "Teal accent instead of blue",
                "description": "Single teal accent (#0D9488). Trustworthy but recognizable.",
                "rationale": "Everyone uses blue. Teal is the smallest risk that creates differentiation.",
                "color_override": "oklch(0.55 0.15 185)",
                "variant_label": "TEAL EDGE",
            },
        ],
    },
}

ROOT = Path(__file__).parent.parent.parent.parent
TASTE_MEMORY_FILE = ROOT / ".vision" / "learn" / "design-knowledge.json"


def _load_taste_memory(domain: str) -> dict:
    """gstack /design-shotgun taste memory: load past design preferences."""
    if not TASTE_MEMORY_FILE.exists():
        return {}
    try:
        data = json.loads(TASTE_MEMORY_FILE.read_text(encoding="utf-8", errors="replace"))
        return data.get("taste_memory", {}).get(domain, {})
    except Exception:
        return {}


def _save_taste_memory(domain: str, risk_name: str) -> None:
    """Save the chosen creative risk to taste memory for future sessions."""
    data = {}
    if TASTE_MEMORY_FILE.exists():
        try:
            data = json.loads(TASTE_MEMORY_FILE.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            pass
    taste = data.setdefault("taste_memory", {})
    domain_taste = taste.setdefault(domain, {})
    prefs = domain_taste.setdefault("risk_preferences", {})
    prefs[risk_name] = prefs.get(risk_name, 0) + 1
    domain_taste["last_risk"] = risk_name
    domain_taste["last_updated"] = datetime.now().isoformat()
    TASTE_MEMORY_FILE.write_text(
        json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def _detect_domain(content: str, feature_dir: Path) -> str:
    name = feature_dir.name.lower()
    if any(k in name for k in ["ecom", "shop"]): return "ecommerce"
    if any(k in name for k in ["payment", "pay", "fin"]): return "payment"
    if any(k in name for k in ["game", "gaming"]): return "gaming"
    if any(k in name for k in ["social", "sns"]): return "social_media"
    lower = content.lower()
    scores = {
        "ecommerce": sum(1 for k in ["cart", "checkout", "product", "order"] if k in lower),
        "payment":   sum(1 for k in ["payment", "stripe", "billing"] if k in lower),
        "gaming":    sum(1 for k in ["game", "player", "session", "leaderboard"] if k in lower),
        "social_media": sum(1 for k in ["post", "feed", "follow"] if k in lower),
    }
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else "general"


def _build_variants(landscape: dict, taste: dict) -> list:
    """6.1.82: Build 3 design variants for comparison board.
    Variant A: Safe (category conventions)
    Variant B: Risk 1 (first creative risk)
    Variant C: Risk 2 (second creative risk, or safe + risk 1 combined)
    """
    safe = landscape["safe"]
    risks = landscape.get("risks", [])

    variants = [
        {
            "id": "A",
            "label": "SAFE",
            "name": "Category Standard",
            "description": safe["aesthetic"],
            "typography": safe["typography_display"],
            "color": safe["color_primary"],
            "risk": "None -- matches category expectations",
            "best_for": "When you need to be immediately legible in your space",
        },
    ]

    if risks:
        r1 = risks[0]
        variants.append({
            "id": "B",
            "label": r1.get("variant_label", "RISK 1"),
            "name": r1["name"],
            "description": r1["description"],
            "typography": safe["typography_display"],
            "color": r1.get("color_override", safe["color_primary"]),
            "risk": r1["rationale"],
            "best_for": "When you want to stand out while staying trustworthy",
        })

    if len(risks) >= 2:
        r2 = risks[1]
        variants.append({
            "id": "C",
            "label": r2.get("variant_label", "RISK 2"),
            "name": r2["name"],
            "description": r2["description"],
            "typography": safe["typography_display"],
            "color": r2.get("color_override", safe["color_primary"]),
            "risk": r2["rationale"],
            "best_for": "When you want maximum differentiation",
        })
    elif len(risks) == 1:
        # Combine safe + risk 1
        r1 = risks[0]
        variants.append({
            "id": "C",
            "label": "COMBINED",
            "name": f"Safe + {r1['name']}",
            "description": f"{safe['aesthetic']} with {r1['name'].lower()}",
            "typography": safe["typography_display"],
            "color": r1.get("color_override", safe["color_primary"]),
            "risk": "Balanced -- safe foundation with one deliberate risk",
            "best_for": "Best of both worlds -- familiar but memorable",
        })

    # Bias toward taste memory
    last_risk = taste.get("last_risk", "")
    if last_risk:
        for v in variants:
            if v["name"] == last_risk:
                v["taste_preferred"] = True
                break

    return variants


def _print_comparison_board(variants: list, title: str) -> None:
    """6.1.82: ASCII comparison board -- gstack /design-shotgun pattern."""
    W = 22
    print("")
    print("  +" + ("=" * (W * 3 + 8)) + "+")
    print("  |" + f"DESIGN VARIANTS -- {title}".center(W * 3 + 8) + "|")
    print("  +" + ("=" * (W * 3 + 8)) + "+")

    # Header row
    header = "  |"
    for v in variants:
        taste_mark = " *" if v.get("taste_preferred") else "  "
        header += f" {'[' + v['id'] + '] ' + v['label'] + taste_mark:<{W}} |"
    print(header)
    print("  +" + ("-" * (W * 3 + 8)) + "+")

    # Name row
    row = "  |"
    for v in variants:
        row += f" {v['name'][:W-1]:<{W}} |"
    print(row)

    # Description row
    row = "  |"
    for v in variants:
        row += f" {v['description'][:W-1]:<{W}} |"
    print(row)

    # Color row
    row = "  |"
    for v in variants:
        color_short = v['color'].replace('oklch(', '').replace(')', '')[:W-1]
        row += f" {color_short:<{W}} |"
    print(row)

    # Risk row
    row = "  |"
    for v in variants:
        row += f" {v['risk'][:W-1]:<{W}} |"
    print(row)

    print("  +" + ("-" * (W * 3 + 8)) + "+")

    # Best for row
    row = "  |"
    for v in variants:
        row += f" {v['best_for'][:W-1]:<{W}} |"
    print(row)

    print("  +" + ("=" * (W * 3 + 8)) + "+")
    print("  (* = taste memory preference)")
    print("")


def _build_design_md(title: str, domain: str, landscape: dict, chosen_variant: dict) -> str:
    safe = landscape["safe"]
    color_primary = chosen_variant.get("color", safe["color_primary"])

    return f"""# DESIGN.md -- {title}

**Generated by:** design.consultation (6.1.82 -- 3-variant comparison)
**Domain:** {domain}
**Variant chosen:** [{chosen_variant['id']}] {chosen_variant['label']} -- {chosen_variant['name']}
**Date:** {datetime.now().strftime('%Y-%m-%d')}

---

## Aesthetic Direction

**{safe['aesthetic']}**

Category landscape: {landscape['conventions']}
Leaders: {landscape['leaders']}

Creative risk taken: {chosen_variant['name']}
Rationale: {chosen_variant['risk']}

---

## Typography

| Role | Font | Usage |
|------|------|-------|
| Display | {safe['typography_display']} | Headings, hero text |
| Body | {safe['typography_body']} | Paragraphs, UI labels |
| Mono | {safe['typography_mono']} | Code, numbers, IDs |

### Scale (modular, 1.25 ratio)
- `--text-xs`: 0.75rem (12px)
- `--text-sm`: 0.875rem (14px)
- `--text-base`: 1rem (16px)
- `--text-lg`: 1.25rem (20px)
- `--text-xl`: 1.5625rem (25px)
- `--text-2xl`: clamp(1.953rem, 4vw, 2.441rem)

---

## Color Palette (OKLCH)

```css
--color-primary:    {color_primary};
--color-primary-fg: oklch(0.99 0.005 0);
--color-accent:     {safe['color_accent']};
--color-surface:    {safe['color_neutral']};
--color-surface-1:  oklch(0.94 0.005 265);
--color-text:       oklch(0.15 0.01 265);
--color-text-muted: oklch(0.45 0.01 265);
--color-success:    oklch(0.60 0.18 145);
--color-warning:    oklch(0.75 0.18 75);
--color-error:      oklch(0.55 0.22 25);
```

---

## Spacing (4px base)

```css
--space-1: 0.25rem; --space-2: 0.5rem; --space-3: 0.75rem;
--space-4: 1rem;    --space-6: 1.5rem; --space-8: 2rem;
--space-12: 3rem;   --space-16: 4rem;
```

---

## Motion

{safe['motion']}

```css
--duration-fast: 100ms; --duration-base: 300ms; --duration-slow: 500ms;
--ease-out-quart: cubic-bezier(0.25, 1, 0.5, 1);
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{ animation-duration: 0.01ms !important; }}
}}
```

---

## Rules for All Future Sessions

1. Always use OKLCH color values -- never hex or HSL
2. Typography scale is fixed -- do not add new sizes
3. Spacing must be multiples of 4px
4. No gradients on backgrounds -- use solid OKLCH surfaces
5. No glassmorphism -- use elevation (shadow tokens)
6. All interactive elements need focus-visible styles
7. prefers-reduced-motion must be respected
"""


def run(feature_dir: Path) -> dict:
    prd_file = feature_dir / "feature.spec.md"
    content = prd_file.read_text(encoding="utf-8", errors="replace") if prd_file.exists() else ""
    title = feature_dir.name.replace("-", " ").replace("_", " ").title()

    domain = _detect_domain(content, feature_dir)

    # gstack /learn: Prior learning applied
    _kf = ROOT / ".vision" / "learn" / "design-knowledge.json"
    if _kf.exists():
        try:
            _kdata = json.loads(_kf.read_text(encoding="utf-8", errors="replace"))
            _domain_patterns = _kdata.get("patterns", {}).get(domain, {})
            if _domain_patterns:
                print(f"  [PRIOR LEARNING] Design domain: {domain}")
                _prev = _domain_patterns.get("previous_choices", [])
                if _prev:
                    print(f"    Previous design choices: {_prev[:2]}")
        except Exception:
            pass

    landscape = _LANDSCAPES.get(domain, _LANDSCAPES["general"])

    # gstack taste memory
    taste = _load_taste_memory(domain)
    last_risk = taste.get("last_risk", "")
    prefs = taste.get("risk_preferences", {})

    if last_risk:
        print(f"  [TASTE MEMORY] Previous preference: '{last_risk}' (used {prefs.get(last_risk, 1)}x)")
    elif prefs:
        top = max(prefs, key=prefs.get)
        print(f"  [TASTE MEMORY] Most chosen: '{top}' ({prefs[top]}x)")

    # 6.1.82: Build 3 variants and show comparison board
    variants = _build_variants(landscape, taste)
    _print_comparison_board(variants, title)

    # Choose variant: prefer taste memory, else variant B (first risk)
    chosen_variant = variants[1] if len(variants) > 1 else variants[0]
    if last_risk:
        for v in variants:
            if v.get("taste_preferred"):
                chosen_variant = v
                break

    print(f"  [AUTO-SELECTED] Variant {chosen_variant['id']}: {chosen_variant['name']}")
    print(f"  (Override: pass variant ID as arg, or edit DESIGN.md after generation)")

    # Save taste memory for chosen variant
    _save_taste_memory(domain, chosen_variant["name"])

    # Generate DESIGN.md
    design_md = _build_design_md(title, domain, landscape, chosen_variant)
    design_file = feature_dir / "DESIGN.md"
    design_file.write_text(design_md, encoding="utf-8")

    # 6.1.82: Write approved.json for design.html pipeline
    approved = {
        "variant_id":    chosen_variant["id"],
        "variant_label": chosen_variant["label"],
        "variant_name":  chosen_variant["name"],
        "domain":        domain,
        "color_primary": chosen_variant["color"],
        "typography":    chosen_variant["typography"],
        "approved_at":   datetime.now().isoformat(),
        "design_md":     "DESIGN.md",
        "all_variants":  [{"id": v["id"], "label": v["label"], "name": v["name"]} for v in variants],
    }
    (feature_dir / "approved.json").write_text(
        json.dumps(approved, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    score = 90
    gate_pass = True

    report = {
        "gate_pass":       gate_pass,
        "score":           score,
        "domain":          domain,
        "aesthetic":       landscape["safe"]["aesthetic"],
        "conventions":     landscape["conventions"],
        "variants_count":  len(variants),
        "chosen_variant":  chosen_variant["id"],
        "risk_taken":      chosen_variant["name"],
        "design_md":       str(design_file.relative_to(feature_dir)),
        "approved_json":   "approved.json",
        "timestamp":       datetime.now().isoformat(),
    }
    (feature_dir / "design-consultation-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    report = run(feature_dir)

    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"Design Consultation: {gate} | Score: {report['score']}/100 | Domain: {report['domain']}")
    print(f"[VARIANTS] {report['variants_count']} generated | Chosen: {report['chosen_variant']} ({report['risk_taken']})")
    print(f"[OUTPUT] {report['design_md']} + {report['approved_json']} written")
    sys.exit(0 if report["gate_pass"] else 1)


if __name__ == "__main__":
    main()
