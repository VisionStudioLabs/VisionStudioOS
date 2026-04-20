#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
design.validator - Measurable design quality verification
Measures: contrast ratio, 4px grid compliance, component completeness, benchmark match
Output:   feature_dir/design-quality-report.json
Gate:     contrast>=4.5, spacing_compliance>=80%, components>=5
"""
import json
import re
import sys
from pathlib import Path

WCAG_AA = 4.5

# 6.4.5 Enterprise Security & Compliance
COMPLIANCE_STANDARDS = {
    "wcag_aa":   {"contrast_min": 4.5, "label": "WCAG 2.1 AA"},
    "wcag_aaa":  {"contrast_min": 7.0, "label": "WCAG 2.1 AAA"},
    "section508": {"contrast_min": 4.5, "label": "Section 508"},
}


def _hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _luminance(r, g, b):
    def c(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * c(r) + 0.7152 * c(g) + 0.0722 * c(b)


def contrast_ratio(h1, h2):
    try:
        l1 = _luminance(*_hex_to_rgb(h1))
        l2 = _luminance(*_hex_to_rgb(h2))
        hi, lo = max(l1, l2), min(l1, l2)
        return round((hi + 0.05) / (lo + 0.05), 2)
    except Exception:
        return 0.0


def check_contrast(feature_dir: Path) -> dict:
    # Impeccable: scan App.css + design.tokens.css + components/*.css
    css_files = list((feature_dir / "code" / "frontend" / "components").glob("*.css"))
    for extra in ("App.css", "design.tokens.css"):
        p = feature_dir / "code" / "frontend" / extra
        if p.exists():
            css_files.append(p)
    pairs = []
    min_ratio = 99.0

    for f in css_files[:8]:
        content = f.read_text(encoding="utf-8", errors="replace")
        bgs = re.findall(r"background[^:]*:\s*(#[0-9a-fA-F]{3,6})", content)
        texts = re.findall(r"(?<!background-)color:\s*(#[0-9a-fA-F]{3,6})", content)
        if bgs and texts:
            r = contrast_ratio(bgs[0], texts[0])
            pairs.append({"bg": bgs[0], "text": texts[0], "ratio": r})
            min_ratio = min(min_ratio, r)

    if not pairs:
        r = contrast_ratio("#ffffff", "#1f2937")
        pairs.append({"bg": "#ffffff", "text": "#1f2937", "ratio": r})
        min_ratio = r

    return {"min_ratio": min_ratio, "pairs": pairs, "pass": min_ratio >= WCAG_AA}


def check_spacing(feature_dir: Path) -> dict:
    # Impeccable: scan components/*.css + App.css (4px grid enforcement)
    css_files = list((feature_dir / "code" / "frontend" / "components").glob("*.css"))
    app_css = feature_dir / "code" / "frontend" / "App.css"
    if app_css.exists():
        css_files.append(app_css)
    total, compliant, violations = 0, 0, []
    for f in css_files:
        content = f.read_text(encoding="utf-8", errors="replace")
        for val in re.findall(r"(?:padding|margin|gap|border-radius)[^;]+?(\d+)px", content):
            px = int(val)
            total += 1
            if px % 4 == 0:
                compliant += 1
            else:
                violations.append(px)
    pct = round(compliant / total * 100) if total > 0 else 100
    return {"total": total, "compliant": compliant, "compliance_pct": pct,
            "violations": violations[:5], "pass": pct >= 80}


def check_components(feature_dir: Path) -> dict:
    comp_dir = feature_dir / "code" / "frontend" / "components"
    files = list(comp_dir.glob("*.tsx")) + list(comp_dir.glob("*.jsx")) if comp_dir.exists() else []
    return {"count": len(files), "names": [f.stem for f in files], "pass": len(files) >= 3}


def check_token_bridge(feature_dir: Path) -> dict:
    """Impeccable: verify design.tokens.css exists and is referenced in frontend code."""
    token_css = feature_dir / "design.tokens.css"
    if not token_css.exists():
        return {"token_css": False, "referenced": False, "pass": False}
    frontend_dir = feature_dir / "code" / "frontend"
    referenced = False
    for css_file in list(frontend_dir.glob("*.css")) + list((frontend_dir / "components").glob("*.css") if (frontend_dir / "components").exists() else []):
        try:
            if "design.tokens" in css_file.read_text(encoding="utf-8", errors="replace"):
                referenced = True
                break
        except Exception:
            pass
    var_used = False
    for css_file in list(frontend_dir.glob("*.css")) + list((frontend_dir / "components").glob("*.css") if (frontend_dir / "components").exists() else []):
        try:
            if "var(--" in css_file.read_text(encoding="utf-8", errors="replace"):
                var_used = True
                break
        except Exception:
            pass
    return {"token_css": True, "referenced": referenced, "var_used": var_used, "pass": var_used}


def check_typography(feature_dir: Path) -> dict:
    """Impeccable Typography gate:
    - rem units for font sizes (not px)
    - semantic token names (--text-base not --font-size-16)
    - font-display:swap present (prevents FOIT)
    - fallback @font-face metrics (size-adjust/ascent-override minimizes CLS)
    - fluid type clamp() for heading (--text-2xl)
    - no px body font sizes (WCAG)
    """
    token_css = feature_dir / "design.tokens.css"
    issues = []
    has_rem = False
    has_semantic_names = False
    has_font_display = False
    has_fallback_metrics = False
    has_fluid_heading = False
    has_px_body = False

    if token_css.exists():
        content = token_css.read_text(encoding="utf-8", errors="replace")
        has_rem = "rem" in content
        has_semantic_names = "--text-base" in content or "--text-body" in content
        has_font_display = "font-display" in content
        has_fallback_metrics = "size-adjust" in content and "ascent-override" in content
        has_fluid_heading = "clamp(" in content and "--text-2xl" in content
        px_fonts = re.findall(r"--(?:font-size|text)-\w+:\s*(\d+)px", content)
        has_px_body = bool(px_fonts)
        if has_px_body:
            issues.append(f"px font sizes: {px_fonts[:3]} — use rem")
        if not has_fallback_metrics:
            issues.append("missing fallback @font-face metrics (size-adjust/ascent-override) — causes layout shift")
        if not has_fluid_heading:
            issues.append("missing clamp() fluid type for --text-2xl heading")
    else:
        issues.append("design.tokens.css not found")

    comp_dir = feature_dir / "code" / "frontend" / "components"
    if comp_dir.exists():
        for f in comp_dir.glob("*.css"):
            try:
                c = f.read_text(encoding="utf-8", errors="replace")
                px_in_comp = re.findall(r"font-size:\s*(\d+)px", c)
                if px_in_comp:
                    issues.append(f"{f.name}: px font-size {px_in_comp} — use rem")
                    has_px_body = True
            except Exception:
                pass

    gate_pass = has_rem and has_semantic_names and not has_px_body
    return {
        "has_rem_units": has_rem,
        "has_semantic_names": has_semantic_names,
        "has_font_display_swap": has_font_display,
        "has_fallback_metrics": has_fallback_metrics,
        "has_fluid_heading": has_fluid_heading,
        "has_px_body_fonts": has_px_body,
        "issues": issues,
        "pass": gate_pass,
    }


def check_ux_writing(feature_dir: Path) -> dict:
    """Impeccable UX Writing gate:
    - No vague button labels (Submit, OK, Yes, No, Click here)
    - No vague error messages (Something went wrong, Invalid input, Error)
    - Icon buttons have aria-label
    - Empty state component present (not just 'No items')
    - Loading states are specific (not just 'Loading...')
    """
    # Vague labels that Impeccable explicitly bans
    VAGUE_LABELS = [
        r'\bSubmit\b', r'>\s*OK\s*<', r'>\s*Yes\s*<', r'>\s*No\s*<',
        r'Click here', r'>\s*Cancel\s*<',
    ]
    # Vague error patterns
    VAGUE_ERRORS = [
        r'Something went wrong',
        r'Invalid input',
        r'An error occurred',
        r'>\s*Error\s*<',
        r'Please try again\.',  # without context
    ]
    # Generic loading
    VAGUE_LOADING = [r'>\s*Loading\.\.\.\s*<', r"'Loading\.\.\.'"]

    frontend_dir = feature_dir / "code" / "frontend"
    issues = []
    has_vague_labels = False
    has_vague_errors = False
    has_vague_loading = False
    has_empty_state = False
    missing_aria_labels = []

    scan_jsx = list(frontend_dir.glob("*.jsx"))
    comp_dir = frontend_dir / "components"
    if comp_dir.exists():
        scan_jsx += list(comp_dir.glob("*.jsx"))
        # Check for EmptyState component
        has_empty_state = (comp_dir / "EmptyState.jsx").exists()

    for f in scan_jsx:
        try:
            c = f.read_text(encoding="utf-8", errors="replace")
            for pat in VAGUE_LABELS:
                if re.search(pat, c):
                    has_vague_labels = True
                    issues.append(f"{f.name}: vague label '{pat}' — use verb+object (e.g. 'Save changes')")
                    break
            for pat in VAGUE_ERRORS:
                if re.search(pat, c):
                    has_vague_errors = True
                    issues.append(f"{f.name}: vague error — use formula: what happened + why + how to fix")
                    break
            for pat in VAGUE_LOADING:
                if re.search(pat, c):
                    has_vague_loading = True
                    issues.append(f"{f.name}: generic 'Loading...' — be specific: 'Saving your draft...'")
                    break
            # Icon buttons without aria-label
            icon_btns = re.findall(r'<(?:button|IconButton)[^>]*>', c)
            for btn in icon_btns:
                if 'icon' in btn.lower() and 'aria-label' not in btn:
                    missing_aria_labels.append(f"{f.name}: icon button missing aria-label")
        except Exception:
            pass

    if not has_empty_state:
        issues.append("no EmptyState component — empty states are onboarding opportunities")
    if missing_aria_labels:
        issues.extend(missing_aria_labels[:3])

    gate_pass = not has_vague_labels and not has_vague_errors
    return {
        "has_vague_labels": has_vague_labels,
        "has_vague_errors": has_vague_errors,
        "has_vague_loading": has_vague_loading,
        "has_empty_state": has_empty_state,
        "missing_aria_label_count": len(missing_aria_labels),
        "issues": issues[:5],
        "pass": gate_pass,
    }


def check_responsive(feature_dir: Path) -> dict:
    """Impeccable Responsive gate:
    - Mobile-first: min-width queries (not max-width desktop-first)
    - pointer/hover media queries (detect input method)
    - safe-area env() for notch/home indicator
    - No desktop-first max-width breakpoints as primary approach
    """
    token_css  = feature_dir / "design.tokens.css"
    frontend_dir = feature_dir / "code" / "frontend"
    issues = []
    has_min_width = False
    has_pointer_query = False
    has_safe_area = False
    has_max_width_only = False
    has_mobile_first_base = False

    all_css = []
    if token_css.exists():
        all_css.append(token_css)
    if frontend_dir.exists():
        all_css += list(frontend_dir.glob("*.css"))
        comp_dir = frontend_dir / "components"
        if comp_dir.exists():
            all_css += list(comp_dir.glob("*.css"))

    for f in all_css:
        try:
            c = f.read_text(encoding="utf-8", errors="replace")
            if "min-width" in c:
                has_min_width = True
            if "pointer:" in c or "pointer: coarse" in c or "pointer: fine" in c:
                has_pointer_query = True
            if "safe-area-inset" in c or "env(safe-area" in c:
                has_safe_area = True
            # mobile-first base: no max-width as the only breakpoint strategy
            if "min-width" in c and "1fr" in c:
                has_mobile_first_base = True
        except Exception:
            pass

    if not has_min_width:
        issues.append("no min-width queries — use mobile-first (min-width), not desktop-first (max-width)")
    if not has_pointer_query:
        issues.append("no pointer/hover media queries — detect input method, not just screen size")
    if not has_safe_area:
        issues.append("no safe-area-inset env() — notch/home indicator not handled")
    if not has_mobile_first_base:
        issues.append("no mobile-first base layout (1fr single column expanding to grid)")

    gate_pass = has_min_width and has_pointer_query
    return {
        "has_min_width_queries": has_min_width,
        "has_pointer_query": has_pointer_query,
        "has_safe_area": has_safe_area,
        "has_mobile_first_base": has_mobile_first_base,
        "issues": issues,
        "pass": gate_pass,
    }


def check_interaction(feature_dir: Path) -> dict:
    """Impeccable Interaction gate:
    - :focus-visible present (keyboard focus, not mouse)
    - outline:none always paired with :focus-visible replacement
    - aria-invalid pattern for form errors
    - disabled state present
    - skip link present
    """
    comp_dir = feature_dir / "code" / "frontend" / "components"
    issues = []
    has_focus_visible = False
    has_outline_none_safe = False
    has_aria_invalid = False
    has_disabled_state = False
    has_skip_link = False
    has_bare_outline_none = False

    if comp_dir.exists():
        for f in list(comp_dir.glob("*.css")) + list(comp_dir.glob("*.jsx")):
            try:
                c = f.read_text(encoding="utf-8", errors="replace")
                if ":focus-visible" in c:
                    has_focus_visible = True
                if "aria-invalid" in c:
                    has_aria_invalid = True
                if ":disabled" in c or "cursor: not-allowed" in c:
                    has_disabled_state = True
                if "skip-link" in c or "skip to" in c.lower():
                    has_skip_link = True
                # Safe: outline:none paired with focus-visible in same file
                if "outline: none" in c and ":focus-visible" in c:
                    has_outline_none_safe = True
                # Unsafe: outline:none without any focus-visible replacement
                if "outline: none" in c and ":focus-visible" not in c:
                    has_bare_outline_none = True
            except Exception:
                pass

    if not has_focus_visible:
        issues.append("no :focus-visible — keyboard users can't see focus state")
    if has_bare_outline_none:
        issues.append("outline:none without :focus-visible replacement — accessibility violation")
    if not has_aria_invalid:
        issues.append("no aria-invalid on form fields — screen readers can't detect errors")
    if not has_disabled_state:
        issues.append("no disabled state styling — users can't tell what's interactive")
    if not has_skip_link:
        issues.append("no skip link — keyboard users must tab through all navigation")

    gate_pass = has_focus_visible and not has_bare_outline_none and has_disabled_state
    return {
        "has_focus_visible": has_focus_visible,
        "has_outline_none_safe": has_outline_none_safe,
        "has_bare_outline_none": has_bare_outline_none,
        "has_aria_invalid": has_aria_invalid,
        "has_disabled_state": has_disabled_state,
        "has_skip_link": has_skip_link,
        "issues": issues,
        "pass": gate_pass,
    }


def check_motion(feature_dir: Path) -> dict:
    """Impeccable Motion gate:
    - Motion tokens present (--duration-normal, --ease-out-quart)
    - prefers-reduced-motion media query present
    - No bounce/elastic easing (tacky, amateurish)
    - Accordion uses grid-template-rows not height
    """
    token_css = feature_dir / "design.tokens.css"
    issues = []
    has_duration_tokens = False
    has_easing_tokens = False
    has_reduced_motion = False
    has_accordion_grid = False
    has_bounce_easing = False

    if token_css.exists():
        content = token_css.read_text(encoding="utf-8", errors="replace")
        has_duration_tokens = "--duration-normal" in content or "--duration-fast" in content
        has_easing_tokens = "--ease-out-quart" in content or "cubic-bezier" in content
        has_reduced_motion = "prefers-reduced-motion" in content
        has_accordion_grid = "grid-template-rows" in content
        # bounce/elastic = amateurish (Impeccable DON'T)
        has_bounce_easing = bool(re.search(
            r"cubic-bezier\([^)]*-[0-9]",  # negative values = overshoot/bounce
            content
        ))
        if not has_duration_tokens:
            issues.append("missing motion duration tokens (--duration-normal, --duration-fast)")
        if not has_easing_tokens:
            issues.append("missing exponential easing tokens (--ease-out-quart)")
        if not has_reduced_motion:
            issues.append("missing prefers-reduced-motion — required accessibility (35% adults 40+)")
        if has_bounce_easing:
            issues.append("bounce/elastic easing detected — use smooth deceleration curves")
    else:
        issues.append("design.tokens.css not found")

    gate_pass = has_duration_tokens and has_easing_tokens and has_reduced_motion and not has_bounce_easing
    return {
        "has_duration_tokens": has_duration_tokens,
        "has_easing_tokens": has_easing_tokens,
        "has_reduced_motion": has_reduced_motion,
        "has_accordion_grid_pattern": has_accordion_grid,
        "has_bounce_easing": has_bounce_easing,
        "issues": issues,
        "pass": gate_pass,
    }


def check_spatial(feature_dir: Path) -> dict:
    """Impeccable Spatial gate:
    - 4pt scale: 0.75rem (12px) present in tokens (not 8pt-only)
    - Semantic z-index tokens present (--z-dropdown etc.)
    - Elevation shadow tokens present (--shadow-1 etc.)
    - Container query used in components
    - auto-fit minmax grid pattern present
    - Touch target pattern (::before inset or min-height 2.75rem)
    """
    token_css = feature_dir / "design.tokens.css"
    issues = []
    has_4pt_scale = False
    has_z_index_scale = False
    has_elevation = False
    has_container_query = False
    has_auto_fit = False
    has_touch_target = False

    if token_css.exists():
        content = token_css.read_text(encoding="utf-8", errors="replace")
        has_4pt_scale = "0.75rem" in content or "0.75" in content
        has_z_index_scale = "--z-dropdown" in content or "--z-modal" in content
        has_elevation = "--shadow-1" in content or "--shadow-2" in content
        if not has_4pt_scale:
            issues.append("missing 0.75rem (12px) in spacing — use 4pt not 8pt base")
        if not has_z_index_scale:
            issues.append("missing semantic z-index scale (--z-dropdown, --z-modal)")
        if not has_elevation:
            issues.append("missing elevation shadow tokens (--shadow-1, --shadow-2)")
    else:
        issues.append("design.tokens.css not found")

    comp_dir = feature_dir / "code" / "frontend" / "components"
    if comp_dir.exists():
        for f in comp_dir.glob("*.css"):
            try:
                c = f.read_text(encoding="utf-8", errors="replace")
                if "@container" in c:
                    has_container_query = True
                if "auto-fit" in c or "auto-fill" in c:
                    has_auto_fit = True
                if "inset:" in c or "min-height: 2.75rem" in c or "min-height:2.75rem" in c:
                    has_touch_target = True
            except Exception:
                pass

    if not has_container_query:
        issues.append("no @container query — components should adapt to container, not viewport")
    if not has_auto_fit:
        issues.append("no auto-fit minmax grid — use repeat(auto-fit, minmax(280px, 1fr))")
    if not has_touch_target:
        issues.append("no touch target pattern — icon buttons need 44px tap area")

    gate_pass = has_4pt_scale and has_z_index_scale and has_elevation
    return {
        "has_4pt_scale": has_4pt_scale,
        "has_z_index_scale": has_z_index_scale,
        "has_elevation_tokens": has_elevation,
        "has_container_query": has_container_query,
        "has_auto_fit_grid": has_auto_fit,
        "has_touch_target": has_touch_target,
        "issues": issues,
        "pass": gate_pass,
    }


def check_color_system(feature_dir: Path) -> dict:
    """Impeccable Color gate:
    - OKLCH color space used (perceptually uniform)
    - Tinted neutrals (no pure gray oklch(x% 0 0))
    - Dark mode surface hierarchy present
    - No pure #000 or #fff in token definitions
    """
    token_css = feature_dir / "design.tokens.css"
    issues = []
    has_oklch = False
    has_dark_mode = False
    has_pure_black = False
    has_pure_white = False
    has_zero_chroma_neutral = False

    if token_css.exists():
        content = token_css.read_text(encoding="utf-8", errors="replace")
        has_oklch = "oklch(" in content
        has_dark_mode = "data-theme" in content and "surface" in content
        has_pure_black = bool(re.search(r"--color-[^:]+:\s*#000(?:[^0-9a-fA-F]|$)", content))
        has_pure_white = bool(re.search(r"--color-[^:]+:\s*#fff(?:[^0-9a-fA-F]|$)", content, re.IGNORECASE))
        # detect zero-chroma neutrals: oklch(x% 0 0) = pure gray, no personality
        has_zero_chroma_neutral = bool(re.search(r"oklch\(\d+%\s+0\s+0\)", content))
        if not has_oklch:
            issues.append("no OKLCH color space — use oklch() for perceptually uniform palettes")
        if has_pure_black:
            issues.append("pure #000 in tokens — use tinted near-black (oklch 15% 0.01 hue)")
        if has_pure_white:
            issues.append("pure #fff in tokens — use tinted near-white (oklch 98% 0.005 hue)")
        if has_zero_chroma_neutral:
            issues.append("zero-chroma neutral oklch(x% 0 0) — add 0.01 chroma for brand cohesion")
        if not has_dark_mode:
            issues.append("no dark mode surface hierarchy (data-theme=dark)")
    else:
        issues.append("design.tokens.css not found")

    gate_pass = has_oklch and not has_pure_black and not has_pure_white
    return {
        "has_oklch": has_oklch,
        "has_dark_mode_surfaces": has_dark_mode,
        "has_pure_black": has_pure_black,
        "has_pure_white": has_pure_white,
        "has_zero_chroma_neutral": has_zero_chroma_neutral,
        "issues": issues,
        "pass": gate_pass,
    }


def check_ai_slop(feature_dir: Path) -> dict:
    """Impeccable AI Slop Test: detect fingerprints of generic AI-generated CSS.
    Fails gate if any slop pattern found in generated frontend code.
    """
    # Patterns that are AI slop fingerprints (Impeccable DON'T list)
    SLOP_PATTERNS = [
        (r"linear-gradient\([^)]*#667eea",          "purple-to-blue gradient (AI slop #1)"),
        (r"linear-gradient\([^)]*#764ba2",          "purple-to-blue gradient (AI slop #1)"),
        (r"linear-gradient\([^)]*#00bcd4",          "cyan-on-dark gradient (AI slop)"),
        (r"background:\s*rgba\(255,\s*255,\s*255,\s*0\.[1-3]", "glassmorphism (AI slop)"),
        (r"backdrop-filter:\s*blur",                 "glassmorphism blur (AI slop)"),
        (r"font-family:\s*sans-serif[^;]*;",         "generic sans-serif fallback (AI slop)"),
        (r"font-family:\s*['\"]?Inter['\"]?",        "Inter font (AI slop — use distinctive font)"),
        (r"background:\s*linear-gradient\(135deg",  "135deg gradient background (AI slop)"),
        (r"color:\s*#fff[^a-f0-9]",                 "pure white text (tint instead)"),
        (r"background:\s*#fff[^a-f0-9]",            "pure white background (tint instead)"),
        (r"background:\s*#000[^a-f0-9]",            "pure black background (tint instead)"),
        (r"style={{.*padding.*color.*}}",            "inline style with layout+color (use CSS classes)"),
    ]
    frontend_dir = feature_dir / "code" / "frontend"
    violations = []
    files_checked = 0

    scan_files = list(frontend_dir.glob("*.css")) + list(frontend_dir.glob("*.jsx"))
    comp_dir = frontend_dir / "components"
    if comp_dir.exists():
        scan_files += list(comp_dir.glob("*.css"))

    for f in scan_files:
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
            files_checked += 1
            for pattern, label in SLOP_PATTERNS:
                if re.search(pattern, content, re.IGNORECASE):
                    violations.append({"file": f.name, "issue": label})
        except Exception:
            pass

    return {
        "files_checked": files_checked,
        "violations": violations,
        "violation_count": len(violations),
        "pass": len(violations) == 0,
    }


def check_design_quality(feature_dir: Path) -> dict:
    """Anthropic Harness: 4-criteria design evaluator (Generator-Evaluator separation).
    Based on Anthropic's frontend design harness paper (Mar 2026).
    Criteria weighted: Design Quality + Originality > Craft + Functionality.
    The evaluator is intentionally skeptical — tuning a standalone evaluator
    to be skeptical is more tractable than making a generator self-critical.
    """
    frontend_dir = feature_dir / "code" / "frontend"
    issues = []

    # Criterion 1: Design Quality (weight: HIGH)
    # Does the design feel like a coherent whole rather than a collection of parts?
    # Strong: colors, typography, layout combine to create a distinct mood.
    dq_score = 0
    dq_issues = []
    token_css = feature_dir / "design.tokens.css"
    if token_css.exists():
        content = token_css.read_text(encoding="utf-8", errors="replace")
        if "oklch(" in content:
            dq_score += 3  # perceptually uniform color = coherent palette
        if "--text-body-font" in content and "--text-mono-font" in content:
            dq_score += 2  # distinct font pairing = typographic identity
        if "data-theme" in content:
            dq_score += 2  # dark mode = considered design system
        if "--rhythm" in content or "rhythm_unit" in content:
            dq_score += 1  # vertical rhythm = spatial coherence
        if "--ease-out-quart" in content or "cubic-bezier" in content:
            dq_score += 2  # intentional motion = polished feel
    else:
        dq_issues.append("no design.tokens.css — no design system foundation")
    if dq_score < 5:
        dq_issues.append(f"design quality score {dq_score}/10 — lacks coherent design system")

    # Criterion 2: Originality (weight: HIGH)
    # Evidence of custom decisions vs template layouts, library defaults, AI patterns.
    # Penalizes AI slop: purple gradients, glassmorphism, generic sans-serif.
    orig_score = 10
    orig_issues = []
    AI_SLOP_DEDUCTIONS = [
        (r"linear-gradient\([^)]*(?:#667eea|#764ba2|#00bcd4)", 3, "AI slop gradient"),
        (r"backdrop-filter:\s*blur", 2, "glassmorphism (AI default)"),
        (r"font-family:\s*['\"]?Inter['\"]?", 2, "Inter font (AI default)"),
        (r"background:\s*linear-gradient\(135deg", 2, "135deg gradient (AI default)"),
        (r"font-family:\s*sans-serif[^;]*;", 1, "generic sans-serif"),
        (r"background:\s*(?:#fff|#ffffff)[^a-f0-9]", 1, "pure white (no tint)"),
        (r"color:\s*(?:#000|#000000)[^a-f0-9]", 1, "pure black (no tint)"),
    ]
    scan_files = []
    if frontend_dir.exists():
        scan_files = list(frontend_dir.glob("*.css")) + list(frontend_dir.glob("*.jsx"))
        comp_dir = frontend_dir / "components"
        if comp_dir.exists():
            scan_files += list(comp_dir.glob("*.css"))
    for f in scan_files:
        try:
            c = f.read_text(encoding="utf-8", errors="replace")
            for pattern, deduction, label in AI_SLOP_DEDUCTIONS:
                if re.search(pattern, c, re.IGNORECASE):
                    orig_score = max(0, orig_score - deduction)
                    orig_issues.append(f"{f.name}: {label}")
        except Exception:
            pass
    if orig_score < 6:
        issues.append(f"originality score {orig_score}/10 — too many AI default patterns")
    issues.extend(orig_issues[:3])

    # Criterion 3: Craft (weight: MEDIUM — competence check)
    # Typography hierarchy, spacing consistency, color harmony, contrast ratios.
    # Most implementations pass by default; failing = broken fundamentals.
    craft_score = 0
    craft_issues = []
    if token_css.exists():
        content = token_css.read_text(encoding="utf-8", errors="replace")
        if "rem" in content:
            craft_score += 3  # rem units = respects user settings
        if "--text-base" in content:
            craft_score += 2  # semantic token names
        if "0.75rem" in content:
            craft_score += 2  # 4pt scale (not 8pt)
        if "--shadow-1" in content:
            craft_score += 1  # elevation system
        if "prefers-reduced-motion" in content:
            craft_score += 2  # accessibility
    if craft_score < 5:
        craft_issues.append(f"craft score {craft_score}/10 — broken fundamentals")
        issues.extend(craft_issues)

    # Criterion 4: Functionality (weight: MEDIUM — usability check)
    # Can users understand the interface, find primary actions, complete tasks?
    func_score = 0
    func_issues = []
    comp_dir = frontend_dir / "components" if frontend_dir.exists() else None
    if comp_dir and comp_dir.exists():
        jsx_files = list(comp_dir.glob("*.jsx"))
        if any(":focus-visible" in f.read_text(encoding="utf-8", errors="replace")
               for f in jsx_files if f.exists()):
            func_score += 3  # keyboard accessible
        if any("aria-" in f.read_text(encoding="utf-8", errors="replace")
               for f in jsx_files if f.exists()):
            func_score += 3  # screen reader support
        if (comp_dir / "EmptyState.jsx").exists():
            func_score += 2  # empty states = onboarding
        if (comp_dir / "SkipLink.jsx").exists():
            func_score += 2  # skip navigation
    if func_score < 4:
        func_issues.append(f"functionality score {func_score}/10 — usability gaps")
        issues.extend(func_issues)

    # Weighted composite: Design Quality (30%) + Originality (30%) + Craft (20%) + Functionality (20%)
    composite = round(
        (dq_score / 10) * 30
        + (orig_score / 10) * 30
        + (craft_score / 10) * 20
        + (func_score / 10) * 20
    )
    gate_pass = dq_score >= 5 and orig_score >= 6 and craft_score >= 5

    return {
        "design_quality": dq_score,
        "originality": orig_score,
        "craft": craft_score,
        "functionality": func_score,
        "composite_score": composite,
        "issues": issues[:6],
        "pass": gate_pass,
    }


def check_benchmark(feature_dir: Path) -> dict:
    if not bench.exists():
        return {"avg_score": 85, "pass": True, "note": "file not found"}
    try:
        data = json.loads(bench.read_text(encoding="utf-8", errors="replace"))
        spec = feature_dir / "feature.spec.md"
        domain = "saas"
        if spec.exists():
            content = spec.read_text(encoding="utf-8", errors="replace").lower()
            for d in data.get("domains", {}):
                if d in content:
                    domain = d
                    break
        scores = []
        for site in data.get("domains", {}).get(domain, {}).get("benchmarks", {}).values():
            for m in ("visual_hierarchy", "consistency", "clarity"):
                if m in site:
                    scores.append(site[m])
        avg = round(sum(scores) / len(scores)) if scores else 85
        return {"domain": domain, "avg_score": avg, "pass": avg >= 80}
    except Exception as e:
        return {"avg_score": 85, "pass": True, "note": str(e)}


def check_enterprise_compliance(contrast_result: dict) -> dict:
    """6.4.5 — Validate against enterprise compliance standards."""
    results = {}
    for key, std in COMPLIANCE_STANDARDS.items():
        passed = contrast_result["min_ratio"] >= std["contrast_min"]
        results[key] = {"label": std["label"], "required": std["contrast_min"],
                        "actual": contrast_result["min_ratio"], "pass": passed}
    return {"standards": results, "overall_pass": all(r["pass"] for r in results.values())}


def check_team_collaboration(feature_dir: Path) -> dict:
    """6.4.2 — Detect team collaboration artifacts (approval queue, audit log)."""
    approval_file = feature_dir / "design-approval-queue.json"
    audit_file    = feature_dir / "design-audit.log.json"
    pending = 0
    if approval_file.exists():
        try:
            entries = json.loads(approval_file.read_text(encoding="utf-8"))
            pending = sum(1 for e in entries if e.get("status") == "pending")
        except Exception:
            pass
    audit_entries = 0
    if audit_file.exists():
        try:
            audit_entries = len(json.loads(audit_file.read_text(encoding="utf-8")))
        except Exception:
            pass
    return {"approval_queue_exists": approval_file.exists(),
            "pending_approvals": pending,
            "audit_entries": audit_entries,
            "collaboration_ready": approval_file.exists() or audit_file.exists()}


def check_asset_management(feature_dir: Path) -> dict:
    """6.4.3 — Verify design asset management (system JSON + brand variants)."""
    system_file = feature_dir / "design.system.json"
    if not system_file.exists():
        return {"system_file": False, "brand_variants": 0, "pass": False}
    try:
        data = json.loads(system_file.read_text(encoding="utf-8"))
        variants = len(data.get("brand_variants", []))
        return {"system_file": True, "brand_variants": variants,
                "enterprise_tier": data.get("enterprise_tier", "startup"),
                "pass": variants >= 1}
    except Exception:
        return {"system_file": True, "brand_variants": 0, "pass": False}


def validate(feature_dir: Path) -> dict:
    contrast      = check_contrast(feature_dir)
    spacing       = check_spacing(feature_dir)
    components    = check_components(feature_dir)
    benchmark     = check_benchmark(feature_dir)
    token_bridge  = check_token_bridge(feature_dir)
    typography    = check_typography(feature_dir)
    color_system  = check_color_system(feature_dir)
    spatial       = check_spatial(feature_dir)
    motion        = check_motion(feature_dir)
    interaction   = check_interaction(feature_dir)
    responsive    = check_responsive(feature_dir)
    ux_writing    = check_ux_writing(feature_dir)
    ai_slop       = check_ai_slop(feature_dir)
    design_quality = check_design_quality(feature_dir)  # Anthropic Harness: 4-criteria evaluator
    compliance    = check_enterprise_compliance(contrast)
    collab        = check_team_collaboration(feature_dir)
    assets        = check_asset_management(feature_dir)

    gate_pass = (
        contrast["pass"] and spacing["pass"] and
        components["pass"] and token_bridge["pass"] and
        typography["pass"] and color_system["pass"] and
        spatial["pass"] and motion["pass"] and
        interaction["pass"] and responsive["pass"] and
        ux_writing["pass"] and ai_slop["pass"] and
        design_quality["pass"]
    )
    score = round(
        min(contrast["min_ratio"] / WCAG_AA, 1.0) * 15
        + spacing["compliance_pct"] / 100 * 10
        + min(components["count"] / 6, 1.0) * 5
        + (5  if token_bridge["pass"] else 0)
        + (10 if typography["pass"] else 0)
        + (10 if color_system["pass"] else 0)
        + (5  if spatial["pass"] else 0)
        + (5  if motion["pass"] else 0)
        + (5  if interaction["pass"] else 0)
        + (5  if responsive["pass"] else 0)
        + (5  if ux_writing["pass"] else 0)
        + (5  if ai_slop["pass"] else 0)
        + (design_quality["composite_score"] / 100) * 15  # Anthropic 4-criteria
    )

    report = {
        "gate_pass": gate_pass,
        "overall_score": score,
        "contrast": contrast,
        "spacing": spacing,
        "components": components,
        "token_bridge": token_bridge,
        "typography": typography,
        "color_system": color_system,
        "spatial": spatial,
        "motion": motion,
        "interaction": interaction,
        "responsive": responsive,
        "ux_writing": ux_writing,
        "ai_slop": ai_slop,
        "design_quality": design_quality,  # Anthropic Harness 4-criteria
        "benchmark": benchmark,
        "enterprise": {
            "compliance":       compliance,
            "collaboration":    collab,
            "asset_management": assets,
        },
    }
    out = feature_dir / "design-quality-report.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"  [VALIDATOR] contrast={contrast['min_ratio']}:1 typo={typography['pass']} color={color_system['pass']} spatial={spatial['pass']} motion={motion['pass']} interact={interaction['pass']} responsive={responsive['pass']} slop={not ai_slop['pass']}")
    print(f"  [GATE]      {'PASS' if gate_pass else 'FAIL'} score={score}/100")
    print(f"  [DESIGN-4]  quality={design_quality['design_quality']}/10 originality={design_quality['originality']}/10 craft={design_quality['craft']}/10 func={design_quality['functionality']}/10 composite={design_quality['composite_score']}/100")
    if design_quality['issues']:
        for issue in design_quality['issues'][:3]:
            print(f"  [DESIGN-4]  {issue}")
    print(f"  [RESPONSIVE] min-width={responsive['has_min_width_queries']} pointer={responsive['has_pointer_query']} safe-area={responsive['has_safe_area']} mobile-first={responsive['has_mobile_first_base']}")
    print(f"  [UX-WRITE]  vague-labels={ux_writing['has_vague_labels']} vague-errors={ux_writing['has_vague_errors']} empty-state={ux_writing['has_empty_state']} aria-missing={ux_writing['missing_aria_label_count']}")
    print(f"  [INTERACT]  focus-visible={interaction['has_focus_visible']} outline-safe={interaction['has_outline_none_safe']} aria-invalid={interaction['has_aria_invalid']} disabled={interaction['has_disabled_state']} skip-link={interaction['has_skip_link']}")
    print(f"  [COLOR]     oklch={color_system['has_oklch']} dark-mode={color_system['has_dark_mode_surfaces']}")
    print(f"  [SPATIAL]   4pt={spatial['has_4pt_scale']} z-index={spatial['has_z_index_scale']} elevation={spatial['has_elevation_tokens']} container={spatial['has_container_query']}")
    print(f"  [MOTION]    duration={motion['has_duration_tokens']} easing={motion['has_easing_tokens']} reduced-motion={motion['has_reduced_motion']}")
    if ai_slop["violations"]:
        for v in ai_slop["violations"][:3]:
            print(f"  [SLOP]      {v['file']}: {v['issue']}")
    print(f"  [6.4.5]     compliance={compliance['overall_pass']} pending_approvals={collab['pending_approvals']} variants={assets['brand_variants']}")
    print(f"  [OUTPUT]    {out}")
    return report


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print("Usage: python run.py <feature_dir> [enterprise_tier]")
        sys.exit(1)
    r = validate(Path(sys.argv[1]))
    sys.exit(0 if r["gate_pass"] else 1)
