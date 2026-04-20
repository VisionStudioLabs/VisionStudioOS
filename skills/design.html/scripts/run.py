#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
design.html -- DESIGN.md -> production-ready React DesignSystem component.
gstack /design-html equivalent for Vision OS (React-native, not Pretext).

Reads DESIGN.md + design-consultation-report.json, generates:
  - DesignSystem.jsx  (ThemeProvider + token exports + component previews)
  - DesignSystem.css  (all CSS custom properties)
  - design-html-report.json
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent.parent


def _load(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return {}


def _parse_design_md(content: str) -> dict:
    """Extract design decisions from DESIGN.md."""
    tokens = {
        "color_primary": "#2563eb",
        "color_bg": "#fafaf9",
        "color_text": "#18181b",
        "color_surface": "#f4f4f2",
        "color_border": "#e5e7eb",
        "font_body": "'Outfit', 'Helvetica Neue', sans-serif",
        "font_display": "",
        "font_mono": "'JetBrains Mono', monospace",
        "spacing_base": "4px",
        "motion_duration": "200ms",
        "motion_easing": "cubic-bezier(0.25, 1, 0.5, 1)",
        "border_radius": "0.5rem",
        "aesthetic": "refined",
    }

    # Extract color primary
    for pat in [
        r'(?i)primary[^\n]*?#([0-9a-f]{6})',
        r'(?i)accent[^\n]*?#([0-9a-f]{6})',
        r'(?i)color[^\n]*?#([0-9a-f]{6})',
    ]:
        m = re.search(pat, content)
        if m:
            tokens["color_primary"] = f"#{m.group(1)}"
            break

    # Extract OKLCH primary
    m = re.search(r'(?i)primary[^\n]*?(oklch\([^)]+\))', content)
    if m:
        tokens["color_primary"] = m.group(1)

    # Extract fonts
    fonts = re.findall(r"'([A-Z][A-Za-z\s]+)'", content)
    if fonts:
        tokens["font_body"] = f"'{fonts[0]}', sans-serif"
    if len(fonts) >= 2:
        tokens["font_display"] = f"'{fonts[1]}', serif"

    # Extract aesthetic/tone
    for tone in ["editorial", "cinematic", "authoritative", "utilitarian", "bold",
                 "playful", "trustworthy", "precise", "refined", "minimal"]:
        if tone in content.lower():
            tokens["aesthetic"] = tone
            break

    # Extract spacing base
    m = re.search(r'(\d+)px\s*base', content, re.IGNORECASE)
    if m:
        tokens["spacing_base"] = f"{m.group(1)}px"

    # Extract motion duration
    m = re.search(r'(\d+)ms', content)
    if m:
        tokens["motion_duration"] = f"{m.group(1)}ms"

    return tokens


def _build_css(tokens: dict, variant: dict) -> str:
    """Generate CSS custom properties from tokens."""
    primary = variant.get("color") or tokens["color_primary"]
    font_body = variant.get("typography") or tokens["font_body"]
    font_display = tokens.get("font_display") or ""
    spacing_base = tokens["spacing_base"]
    base_px = int(re.search(r'\d+', spacing_base).group()) if re.search(r'\d+', spacing_base) else 4

    # Spacing scale (multiples of base)
    sp = {
        "xs":  f"{base_px * 1 / 16:.3f}rem",
        "sm":  f"{base_px * 2 / 16:.3f}rem",
        "md":  f"{base_px * 4 / 16:.3f}rem",
        "lg":  f"{base_px * 6 / 16:.3f}rem",
        "xl":  f"{base_px * 8 / 16:.3f}rem",
        "2xl": f"{base_px * 12 / 16:.3f}rem",
        "3xl": f"{base_px * 16 / 16:.3f}rem",
    }

    font_display_line = f"\n  --font-display: {font_display};" if font_display else ""

    return f""":root {{
  /* ── Colors (from design.consultation) ── */
  --color-primary: {primary};
  --color-background: {tokens['color_bg']};
  --color-text: {tokens['color_text']};
  --color-surface: {tokens['color_surface']};
  --color-border: {tokens['color_border']};
  --color-text-muted: color-mix(in srgb, var(--color-text) 55%, transparent);
  --color-primary-hover: color-mix(in srgb, var(--color-primary) 85%, black);
  --color-error: oklch(45% 0.20 25);
  --color-success: oklch(45% 0.14 155);
  --color-warning: oklch(58% 0.16 70);

  /* ── Typography ── */
  --font-body: {font_body};{font_display_line}
  --font-mono: {tokens['font_mono']};
  --text-xs:   0.75rem;
  --text-sm:   0.875rem;
  --text-base: 1rem;
  --text-lg:   1.125rem;
  --text-xl:   1.25rem;
  --text-2xl:  clamp(1.5rem, 2.5vw, 1.953rem);
  --lh-tight:  1.25;
  --lh-normal: 1.5;
  --lh-loose:  1.75;
  --ls-tight:  -0.025em;
  --ls-normal: 0em;
  --weight-normal: 400;
  --weight-medium: 500;
  --weight-bold:   700;

  /* ── Spacing ({spacing_base} base grid) ── */
  --space-xs:  {sp['xs']};
  --space-sm:  {sp['sm']};
  --space-md:  {sp['md']};
  --space-lg:  {sp['lg']};
  --space-xl:  {sp['xl']};
  --space-2xl: {sp['2xl']};
  --space-3xl: {sp['3xl']};

  /* ── Borders & Shadows ── */
  --radius-sm: 0.25rem;
  --radius-md: {tokens['border_radius']};
  --radius-lg: 0.75rem;
  --radius-full: 9999px;
  --shadow-sm: 0 1px 2px 0 rgba(0,0,0,0.05);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -2px rgba(0,0,0,0.1);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -4px rgba(0,0,0,0.1);

  /* ── Elevation (z-index) ── */
  --z-dropdown: 100;
  --z-sticky:   200;
  --z-modal:    300;
  --z-toast:    400;
  --z-tooltip:  500;

  /* ── Motion ── */
  --duration-fast:   100ms;
  --duration-normal: {tokens['motion_duration']};
  --duration-slow:   400ms;
  --ease-out-quart:  {tokens['motion_easing']};
  --ease-in-out:     cubic-bezier(0.4, 0, 0.2, 1);
}}

/* Reduced motion: respect user preference */
@media (prefers-reduced-motion: reduce) {{
  *, *::before, *::after {{
    animation-duration: 0.01ms !important;
    transition-duration: 0.01ms !important;
  }}
}}

/* Dark mode: surface hierarchy via lightness steps */
@media (prefers-color-scheme: dark) {{
  :root {{
    --color-background: color-mix(in srgb, var(--color-primary) 3%, oklch(12% 0.005 250));
    --color-surface:    color-mix(in srgb, var(--color-primary) 5%, oklch(18% 0.008 250));
    --color-border:     oklch(28% 0.008 250);
    --color-text:       oklch(92% 0.005 250);
    --color-text-muted: oklch(62% 0.008 250);
  }}
}}
"""


def _build_jsx(tokens: dict, variant: dict, feature_name: str) -> str:
    """Generate DesignSystem.jsx with ThemeProvider and token exports."""
    primary = variant.get("color") or tokens["color_primary"]
    font_body = variant.get("typography") or tokens["font_body"]
    variant_name = variant.get("name", "Default")
    aesthetic = tokens.get("aesthetic", "refined")

    return f'''/**
 * DesignSystem.jsx
 * Generated by design.html (Vision OS)
 * Source: DESIGN.md + design.consultation variant "{variant_name}"
 * Aesthetic: {aesthetic}
 *
 * Usage:
 *   import {{ ThemeProvider, tokens }} from './DesignSystem';
 *   <ThemeProvider><App /></ThemeProvider>
 */
import React from 'react';
import './DesignSystem.css';

// ── Token exports (JS access to CSS custom properties) ──────────────────────
export const tokens = {{
  color: {{
    primary:    'var(--color-primary)',
    background: 'var(--color-background)',
    text:       'var(--color-text)',
    surface:    'var(--color-surface)',
    border:     'var(--color-border)',
    textMuted:  'var(--color-text-muted)',
    error:      'var(--color-error)',
    success:    'var(--color-success)',
    warning:    'var(--color-warning)',
  }},
  font: {{
    body:    'var(--font-body)',
    mono:    'var(--font-mono)',
  }},
  text: {{
    xs: 'var(--text-xs)', sm: 'var(--text-sm)', base: 'var(--text-base)',
    lg: 'var(--text-lg)', xl: 'var(--text-xl)', '2xl': 'var(--text-2xl)',
  }},
  space: {{
    xs: 'var(--space-xs)', sm: 'var(--space-sm)', md: 'var(--space-md)',
    lg: 'var(--space-lg)', xl: 'var(--space-xl)', '2xl': 'var(--space-2xl)',
  }},
  radius: {{
    sm: 'var(--radius-sm)', md: 'var(--radius-md)',
    lg: 'var(--radius-lg)', full: 'var(--radius-full)',
  }},
  shadow: {{
    sm: 'var(--shadow-sm)', md: 'var(--shadow-md)', lg: 'var(--shadow-lg)',
  }},
  motion: {{
    fast:   'var(--duration-fast)',
    normal: 'var(--duration-normal)',
    slow:   'var(--duration-slow)',
    ease:   'var(--ease-out-quart)',
  }},
  z: {{
    dropdown: 'var(--z-dropdown)', sticky: 'var(--z-sticky)',
    modal: 'var(--z-modal)', toast: 'var(--z-toast)',
  }},
}};

// ── ThemeProvider ────────────────────────────────────────────────────────────
export function ThemeProvider({{ children, className = '' }}) {{
  return (
    <div
      className={{`design-system-root ${{className}}`}}
      style={{{{ fontFamily: 'var(--font-body)', color: 'var(--color-text)' }}}}
    >
      {{children}}
    </div>
  );
}}

// ── Typography scale preview ─────────────────────────────────────────────────
export function Typography() {{
  return (
    <div style={{{{ padding: 'var(--space-xl)', background: 'var(--color-background)' }}}}>
      <p style={{{{ fontSize: 'var(--text-xs)',   fontFamily: 'var(--font-body)' }}}}>xs — 0.75rem — captions, labels</p>
      <p style={{{{ fontSize: 'var(--text-sm)',   fontFamily: 'var(--font-body)' }}}}>sm — 0.875rem — secondary UI</p>
      <p style={{{{ fontSize: 'var(--text-base)', fontFamily: 'var(--font-body)' }}}}>base — 1rem — body text (WCAG minimum)</p>
      <p style={{{{ fontSize: 'var(--text-lg)',   fontFamily: 'var(--font-body)' }}}}>lg — 1.125rem — emphasized body</p>
      <p style={{{{ fontSize: 'var(--text-xl)',   fontFamily: 'var(--font-body)', fontWeight: 'var(--weight-bold)' }}}}>xl — 1.25rem — section headings</p>
      <p style={{{{ fontSize: 'var(--text-2xl)',  fontFamily: 'var(--font-body)', fontWeight: 'var(--weight-bold)', letterSpacing: 'var(--ls-tight)' }}}}>2xl — clamp — page headings</p>
    </div>
  );
}}

// ── Color palette preview ────────────────────────────────────────────────────
export function ColorPalette() {{
  const swatches = [
    {{ name: 'primary',    value: 'var(--color-primary)' }},
    {{ name: 'background', value: 'var(--color-background)' }},
    {{ name: 'surface',    value: 'var(--color-surface)' }},
    {{ name: 'text',       value: 'var(--color-text)' }},
    {{ name: 'border',     value: 'var(--color-border)' }},
    {{ name: 'error',      value: 'var(--color-error)' }},
    {{ name: 'success',    value: 'var(--color-success)' }},
    {{ name: 'warning',    value: 'var(--color-warning)' }},
  ];
  return (
    <div style={{{{ display: 'flex', flexWrap: 'wrap', gap: 'var(--space-sm)', padding: 'var(--space-xl)' }}}}>
      {{swatches.map(s => (
        <div key={{s.name}} style={{{{ textAlign: 'center' }}}}>
          <div style={{{{
            width: '4rem', height: '4rem',
            background: s.value,
            borderRadius: 'var(--radius-md)',
            border: '1px solid var(--color-border)',
          }}}} />
          <p style={{{{ fontSize: 'var(--text-xs)', marginTop: 'var(--space-xs)', color: 'var(--color-text-muted)' }}}}>{{s.name}}</p>
        </div>
      ))}}
    </div>
  );
}}

// ── Spacing scale preview ────────────────────────────────────────────────────
export function SpacingScale() {{
  const steps = ['xs', 'sm', 'md', 'lg', 'xl', '2xl'];
  return (
    <div style={{{{ padding: 'var(--space-xl)', background: 'var(--color-background)' }}}}>
      {{steps.map(s => (
        <div key={{s}} style={{{{ display: 'flex', alignItems: 'center', gap: 'var(--space-md)', marginBottom: 'var(--space-sm)' }}}}>
          <span style={{{{ fontSize: 'var(--text-xs)', width: '2rem', color: 'var(--color-text-muted)' }}}}>{{s}}</span>
          <div style={{{{
            height: '1rem',
            width: `var(--space-${{s}})`,
            background: 'var(--color-primary)',
            borderRadius: 'var(--radius-sm)',
          }}}} />
        </div>
      ))}}
    </div>
  );
}}

// ── Design system metadata ───────────────────────────────────────────────────
export const meta = {{
  feature: '{feature_name}',
  variant: '{variant_name}',
  aesthetic: '{aesthetic}',
  primaryColor: '{primary}',
  fontBody: '{font_body}',
  generatedBy: 'design.html (Vision OS)',
  generatedAt: '{datetime.now().strftime("%Y-%m-%d")}',
}};

export default ThemeProvider;
'''


def run(feature_dir: Path) -> dict:
    design_md = feature_dir / "DESIGN.md"
    report_file = feature_dir / "design-consultation-report.json"
    tokens_css = feature_dir / "design.tokens.css"

    # Parse DESIGN.md
    md_content = design_md.read_text(encoding="utf-8", errors="replace") if design_md.exists() else ""
    tokens = _parse_design_md(md_content)

    # Get chosen variant from design.consultation report
    dr = _load(report_file)
    variant = {}
    if dr.get("chosen_variant"):
        variant = dr["chosen_variant"]
    elif dr.get("color_primary"):
        variant = {"color": dr["color_primary"], "name": "Default"}

    # Merge existing design.tokens.css if available
    if tokens_css.exists():
        css_content = tokens_css.read_text(encoding="utf-8", errors="replace")
        # Extract primary color from existing tokens
        m = re.search(r'--color-primary:\s*([^;]+);', css_content)
        if m and not variant.get("color"):
            variant["color"] = m.group(1).strip()

    feature_name = feature_dir.name

    # Generate output files
    src_dir = feature_dir / "code" / "frontend" / "src"
    src_dir.mkdir(parents=True, exist_ok=True)

    css_content = _build_css(tokens, variant)
    jsx_content = _build_jsx(tokens, variant, feature_name)

    (src_dir / "DesignSystem.css").write_text(css_content, encoding="utf-8")
    (src_dir / "DesignSystem.jsx").write_text(jsx_content, encoding="utf-8")

    # Report
    report = {
        "gate_pass": True,
        "files_generated": ["code/frontend/src/DesignSystem.jsx", "code/frontend/src/DesignSystem.css"],
        "variant_used": variant.get("name", "default"),
        "color_primary": variant.get("color") or tokens["color_primary"],
        "font_body": variant.get("typography") or tokens["font_body"],
        "aesthetic": tokens.get("aesthetic", "refined"),
        "source": {
            "design_md": design_md.exists(),
            "consultation_report": report_file.exists(),
            "tokens_css": tokens_css.exists(),
        },
        "timestamp": datetime.now().isoformat(),
    }
    (feature_dir / "design-html-report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    if not feature_dir.is_absolute():
        feature_dir = ROOT / feature_dir

    report = run(feature_dir)
    gate = "[PASS]" if report["gate_pass"] else "[FAIL]"
    print(f"design.html: {gate} | Variant: {report['variant_used']} | Aesthetic: {report['aesthetic']}")
    print(f"  Color: {report['color_primary']} | Font: {report['font_body'][:40]}")
    for f in report["files_generated"]:
        print(f"  [OK] {f}")
    src = report["source"]
    print(f"  Sources: DESIGN.md={'yes' if src['design_md'] else 'no'} "
          f"consultation={'yes' if src['consultation_report'] else 'no'} "
          f"tokens.css={'yes' if src['tokens_css'] else 'no'}")
    sys.exit(0)


if __name__ == "__main__":
    main()
