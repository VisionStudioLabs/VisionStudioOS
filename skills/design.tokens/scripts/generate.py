#!/usr/bin/env python3
"""
Design Tokens Generate Script
Generates design tokens and system guidelines from PRD context
"""

import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

# PHASE 6.4: Enterprise tier definitions
ENTERPRISE_TIERS = {
    "startup":    {"brand_variants": 1, "approval_required": False, "audit_log": False},
    "growth":     {"brand_variants": 3, "approval_required": False, "audit_log": True},
    "enterprise": {"brand_variants": 10, "approval_required": True,  "audit_log": True},
}

class DesignTokensGenerator:
    def __init__(self, feature_dir, enterprise_tier="startup"):
        self.feature_dir = Path(feature_dir)
        self.prd_file = self.feature_dir / "feature.spec.md"
        self.tasks_file = self.feature_dir / "feature.tasks.md"
        self.tokens_file = self.feature_dir / "design.tokens.md"
        self.system_file = self.feature_dir / "design.system.json"
        # 6.4.1 Enterprise Design System Management
        self.tier = ENTERPRISE_TIERS.get(enterprise_tier, ENTERPRISE_TIERS["startup"])
        self.tier_name = enterprise_tier
        # 6.4.4 Approval Workflow
        self.approval_pending = []
        # 6.4.5 Audit log
        self.audit_log: list = []
        
    def generate(self):
        """Main design tokens generation process"""
        if not self.prd_file.exists():
            return self._error_result("PRD file not found")

        prd_content = self.prd_file.read_text(encoding='utf-8')
        tasks_content = self.tasks_file.read_text(encoding='utf-8') if self.tasks_file.exists() else ""

        context = self._analyze_context(prd_content, tasks_content)
        tokens = self._generate_tokens(context)

        # 6.4.1 Multi-brand variant generation
        brand_variants = self._generate_brand_variants(tokens, context)

        # 6.4.4 Approval workflow gate
        if self.tier["approval_required"]:
            self._queue_approval("design_tokens", tokens)

        self._write_tokens_file(tokens, context)
        self._write_system_file(tokens, brand_variants)
        self._write_css_vars(tokens)

        # 6.4.5 Security & compliance audit
        if self.tier["audit_log"]:
            self._record_audit("generate", context, tokens)

        return {
            "timestamp": datetime.now().isoformat(),
            "status": "PENDING_APPROVAL" if self.approval_pending else "SUCCESS",
            "tokens_generated": sum(len(v) for v in tokens.values()),
            "categories": list(tokens.keys()),
            "context_type": context.get('type', 'general'),
            "enterprise_tier": self.tier_name,
            "brand_variants": len(brand_variants),
            "approval_pending": bool(self.approval_pending),
            "audit_entries": len(self.audit_log),
        }
    
    def _analyze_context(self, prd_content, tasks_content):
        """Analyze PRD and tasks to determine design context"""
        context = {
            "type": "general",
            "domain": "web",
            "complexity": "medium",
            "ui_components": [],
            "brand_hints": []
        }
        
        # Determine domain/type
        content_lower = prd_content.lower()
        if any(word in content_lower for word in ["auth", "login", "signup", "security"]):
            context["type"] = "authentication"
        elif any(word in content_lower for word in ["dashboard", "analytics", "chart", "graph"]):
            context["type"] = "dashboard"
        elif any(word in content_lower for word in ["form", "input", "submit", "validation"]):
            context["type"] = "forms"
        elif any(word in content_lower for word in ["mobile", "app", "ios", "android"]):
            context["domain"] = "mobile"
        elif any(word in content_lower for word in ["admin", "management", "control"]):
            context["type"] = "admin"
            
        # Extract UI components from tasks
        if tasks_content:
            components = re.findall(r'(button|input|form|modal|card|table|nav|menu|header|footer)', 
                                  tasks_content.lower())
            context["ui_components"] = list(set(components))
            
        # Determine complexity
        if len(context["ui_components"]) > 5 or "complex" in content_lower:
            context["complexity"] = "high"
        elif len(context["ui_components"]) < 3:
            context["complexity"] = "low"
            
        return context
    
    # ── 6.4 Enterprise helpers ────────────────────────────────────────────

    def _generate_brand_variants(self, base_tokens: dict, context: dict) -> list:
        """6.4.1 / 6.4.3 — Generate multi-brand token variants up to tier limit."""
        limit = self.tier["brand_variants"]
        variant_names = ["default", "dark", "high-contrast",
                         "brand-a", "brand-b", "brand-c",
                         "brand-d", "brand-e", "brand-f", "brand-g"][:limit]
        variants = []
        for name in variant_names:
            variant = json.loads(json.dumps(base_tokens))  # deep copy
            if name == "dark":
                variant["colors"] = {k: self._darken(v) for k, v in variant.get("colors", {}).items()}
            elif name == "high-contrast":
                variant["colors"] = {**variant.get("colors", {}),
                                     "background": "#000000", "text": "#ffffff"}
            variants.append({"name": name, "tokens": variant})
        return variants

    def _darken(self, hex_color: str) -> str:
        """Simple darkening for dark-mode variant."""
        if not hex_color.startswith("#") or len(hex_color) not in (4, 7):
            return hex_color
        try:
            h = hex_color.lstrip("#")
            if len(h) == 3:
                h = "".join(c * 2 for c in h)
            r, g, b = (max(0, int(h[i:i+2], 16) - 40) for i in (0, 2, 4))
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return hex_color

    def _queue_approval(self, artifact: str, payload: dict) -> None:
        """6.4.4 — Add artifact to approval queue (enterprise tier)."""
        entry = {
            "artifact": artifact,
            "requested_at": datetime.now().isoformat(),
            "status": "pending",
            "approver": "design-lead",
        }
        self.approval_pending.append(entry)
        approval_file = self.feature_dir / "design-approval-queue.json"
        existing = json.loads(approval_file.read_text(encoding="utf-8")) if approval_file.exists() else []
        existing.append(entry)
        approval_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")

    def _record_audit(self, action: str, context: dict, tokens: dict) -> None:
        """6.4.5 — Append immutable audit entry for compliance."""
        entry = {
            "action": action,
            "actor": os.environ.get("USER", "ci-system"),
            "timestamp": datetime.now().isoformat(),
            "context_type": context.get("type"),
            "token_count": sum(len(v) for v in tokens.values()),
            "tier": self.tier_name,
        }
        self.audit_log.append(entry)
        audit_file = self.feature_dir / "design-audit.log.json"
        existing = json.loads(audit_file.read_text(encoding="utf-8")) if audit_file.exists() else []
        existing.append(entry)
        audit_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")

    # ── original token generation ─────────────────────────────────────────

    def _generate_tokens(self, context):
        """Generate design tokens based on context"""
        tokens = {}
        tokens["colors"]     = self._generate_colors(context)
        tokens["typography"] = self._generate_typography(context)
        tokens["spacing"]    = self._generate_spacing(context)
        tokens["elevation"]  = self._generate_elevation()
        tokens["motion"]     = self._generate_motion()
        if context["type"] in ["dashboard", "admin"]:
            tokens["shadows"] = self._generate_shadows()
        if "form" in context["ui_components"] or context["type"] == "forms":
            tokens["borders"] = self._generate_borders()
        return tokens
    
    # Impeccable: distinctive font pairings per domain — never Inter/Roboto/system defaults
    _FONT_PAIRS = {
        "authentication": ("'DM Sans', 'Helvetica Neue', sans-serif",   "'DM Mono', 'Fira Code', monospace"),
        "dashboard":      ("'Plus Jakarta Sans', 'Segoe UI', sans-serif", "'JetBrains Mono', monospace"),
        "forms":          ("'Nunito', 'Trebuchet MS', sans-serif",         "'Fira Code', monospace"),
        "admin":          ("'IBM Plex Sans', 'Arial', sans-serif",         "'IBM Plex Mono', monospace"),
        "general":        ("'Outfit', 'Helvetica Neue', sans-serif",       "'JetBrains Mono', monospace"),
    }

    # Impeccable Color: OKLCH-based palettes — perceptually uniform, tinted neutrals
    # OKLCH(lightness% chroma hue): equal lightness steps look equal across hues
    # Tinted neutrals: chroma 0.01 creates subconscious brand cohesion
    # No pure #fff/#000 — always tinted
    _COLOR_PALETTES = {
        "authentication": {
            # Primary: deep trust blue
            "primary":    "oklch(42% 0.18 255)",   # deep blue
            "primary_light": "oklch(72% 0.10 255)", # same hue, lower chroma at high L
            "primary_dark":  "oklch(28% 0.14 255)",
            # Semantic
            "success":    "oklch(45% 0.14 155)",
            "error":      "oklch(45% 0.20 25)",
            "warning":    "oklch(58% 0.16 70)",
            # Tinted neutrals (hue 60 = warm, brand cohesion)
            "background": "oklch(98% 0.005 60)",   # warm white — not pure
            "surface":    "oklch(95% 0.008 60)",
            "text":       "oklch(18% 0.010 60)",   # near-black, warm tint
            "text_muted": "oklch(45% 0.008 60)",
            "border":     "oklch(88% 0.008 60)",
        },
        "dashboard": {
            # Primary: professional blue
            "primary":    "oklch(38% 0.16 250)",
            "primary_light": "oklch(68% 0.09 250)",
            "primary_dark":  "oklch(24% 0.12 250)",
            "success":    "oklch(42% 0.13 155)",
            "error":      "oklch(42% 0.18 25)",
            "warning":    "oklch(55% 0.15 70)",
            "info":       "oklch(48% 0.14 250)",
            # Cool-tinted neutrals (hue 250 = tech, professional)
            "background": "oklch(97% 0.008 250)",
            "surface":    "oklch(93% 0.010 250)",
            "text":       "oklch(15% 0.012 250)",
            "text_muted": "oklch(42% 0.010 250)",
            "border":     "oklch(85% 0.010 250)",
        },
        "forms": {
            "primary":    "oklch(40% 0.20 280)",   # indigo
            "primary_light": "oklch(70% 0.11 280)",
            "primary_dark":  "oklch(26% 0.16 280)",
            "success":    "oklch(40% 0.14 155)",
            "error":      "oklch(44% 0.20 25)",
            "warning":    "oklch(56% 0.16 70)",
            "background": "oklch(98% 0.006 60)",
            "surface":    "oklch(94% 0.008 60)",
            "text":       "oklch(17% 0.010 60)",
            "text_muted": "oklch(44% 0.008 60)",
            "border":     "oklch(87% 0.008 60)",
        },
        "admin": {
            "primary":    "oklch(40% 0.17 255)",
            "primary_light": "oklch(70% 0.09 255)",
            "primary_dark":  "oklch(26% 0.13 255)",
            "success":    "oklch(38% 0.13 155)",
            "error":      "oklch(40% 0.18 25)",
            "warning":    "oklch(54% 0.15 70)",
            "background": "oklch(97% 0.007 250)",
            "surface":    "oklch(93% 0.009 250)",
            "text":       "oklch(14% 0.011 250)",
            "text_muted": "oklch(40% 0.009 250)",
            "border":     "oklch(84% 0.009 250)",
        },
        "general": {
            "primary":    "oklch(45% 0.18 255)",
            "primary_light": "oklch(75% 0.10 255)",
            "primary_dark":  "oklch(30% 0.14 255)",
            "success":    "oklch(44% 0.14 155)",
            "error":      "oklch(46% 0.20 25)",
            "warning":    "oklch(58% 0.16 70)",
            "background": "oklch(98% 0.006 60)",
            "surface":    "oklch(94% 0.008 60)",
            "text":       "oklch(16% 0.010 60)",
            "text_muted": "oklch(44% 0.008 60)",
            "border":     "oklch(86% 0.008 60)",
        },
    }

    # Dark mode surface hierarchy: depth via lighter surfaces, not shadows
    # oklch(12-18%) for base, each level +5% lightness
    _DARK_SURFACES = {
        "surface_1": "oklch(15% 0.010 250)",  # base dark surface
        "surface_2": "oklch(20% 0.010 250)",  # elevated (cards)
        "surface_3": "oklch(25% 0.010 250)",  # higher elevation (modals)
        "text":      "oklch(92% 0.008 250)",  # light text on dark
        "text_muted":"oklch(65% 0.008 250)",
        "border":    "oklch(30% 0.010 250)",
    }

    def _generate_colors(self, context):
        """Impeccable Color:
        - OKLCH color space (perceptually uniform, equal lightness steps look equal)
        - Tinted neutrals (chroma 0.01 creates subconscious brand cohesion)
        - No pure #fff/#000 (always tinted)
        - 2-layer token structure: primitive values in palette, semantic names exposed
        - Dark mode surface hierarchy via lightness, not shadows
        """
        palette = dict(self._COLOR_PALETTES.get(context["type"], self._COLOR_PALETTES["general"]))
        # Add 60-30-10 role annotations as metadata (not tokens, but guides generation)
        palette["_roles"] = {
            "60_neutral": "background + surface (dominant)",
            "30_secondary": "text + border + inactive states",
            "10_accent": "primary (CTAs, highlights, focus) — use sparingly",
        }
        return palette

    def _generate_typography(self, context):
        """Impeccable Typography:
        - Semantic token names: --text-body, --text-heading (not --font-size-16)
        - rem units throughout (respects user browser settings, WCAG)
        - Modular scale: perfect fourth (1.333) for content, major third (1.25) for app UI
        - Vertical rhythm: line-height is the base spacing unit
        - line-height increases for dark backgrounds (perceived weight compensation)
        - 5-size system: xs/sm/base/lg/xl — clear hierarchy, no muddy middle sizes
        """
        is_dark = context.get("type") in ("dashboard", "admin") or context.get("domain") == "dark"
        is_app_ui = context.get("type") in ("dashboard", "admin", "forms")
        is_mobile = context.get("domain") == "mobile"

        # Scale ratio: major third (1.25) for dense app UI, perfect fourth (1.333) for content
        scale = 1.25 if is_app_ui else 1.333
        base_rem = 0.875 if is_mobile else 1.0  # 14px mobile, 16px web (WCAG min)

        # Vertical rhythm: lh_base = base_rem * line_height (e.g. 1rem * 1.5 = 1.5rem = 24px)
        # Dark bg needs +0.05-0.1 line-height (Impeccable non-obvious rule)
        lh_normal = round(1.5 + (0.075 if is_dark else 0.0), 3)
        lh_tight  = round(1.25 + (0.05 if is_dark else 0.0), 3)
        lh_loose  = round(1.75 + (0.05 if is_dark else 0.0), 3)

        # Rhythm unit = base_rem * lh_normal (all spacing should be multiples of this)
        rhythm = round(base_rem * lh_normal, 4)

        font_body, font_mono = self._FONT_PAIRS.get(context["type"], self._FONT_PAIRS["general"])
        return {
            # Semantic names — not value-based
            "font_family":      font_body,
            "font_family_mono": font_mono,
            # 5-size modular scale in rem (never px for body text)
            "text_xs":   f"{round(base_rem * 0.75, 4)}rem",    # captions, legal
            "text_sm":   f"{round(base_rem * 0.875, 4)}rem",   # secondary UI, metadata
            "text_base": f"{base_rem}rem",                      # body — WCAG min 1rem
            "text_lg":   f"{round(base_rem * scale, 4)}rem",   # subheadings, lead
            "text_xl":   f"{round(base_rem * scale ** 2, 4)}rem",  # headings
            "text_2xl":  f"{round(base_rem * scale ** 3, 4)}rem",  # display/hero
            # Line-heights (vertical rhythm anchors)
            "lh_tight":  str(lh_tight),
            "lh_normal": str(lh_normal),
            "lh_loose":  str(lh_loose),
            # Rhythm unit for spacing alignment
            "rhythm_unit": f"{rhythm}rem",
            # Letter spacing
            "ls_tight":  "-0.025em",
            "ls_normal": "0em",
            "ls_wide":   "0.05em",
            # Weights
            "weight_normal": "400",
            "weight_medium": "500",
            "weight_bold":   "700",
        }
    
    def _generate_spacing(self, context):
        """Impeccable Spatial: 4pt base scale (not 8pt — too coarse).
        4pt gives granularity: 4, 8, 12, 16, 24, 32, 48, 64, 96px.
        Semantic names (--space-sm) not value names (--spacing-8).
        All values in rem (respects user browser settings).
        """
        if context.get("domain") == "mobile":
            return {
                "xs":  "0.25rem",   # 4px
                "sm":  "0.5rem",    # 8px
                "md":  "0.75rem",   # 12px — 4pt granularity (was missing)
                "lg":  "1rem",      # 16px
                "xl":  "1.5rem",    # 24px — rhythm unit
                "2xl": "2rem",      # 32px
                "3xl": "3rem",      # 48px
            }
        return {
            "xs":  "0.25rem",   # 4px
            "sm":  "0.5rem",    # 8px
            "md":  "0.75rem",   # 12px — 4pt granularity (was missing in 8pt systems)
            "lg":  "1rem",      # 16px
            "xl":  "1.5rem",    # 24px — rhythm unit (1rem * 1.5 lh)
            "2xl": "2rem",      # 32px
            "3xl": "3rem",      # 48px
            "4xl": "4rem",      # 64px
            "5xl": "6rem",      # 96px
        }

    def _generate_motion(self):
        """Impeccable Motion Design:
        - 100/300/500 duration rule: instant / state-change / layout
        - Exponential easing curves (quart/quint/expo out) — not generic 'ease'
        - Exit animations ~75% of enter duration
        - transform + opacity only (no layout-triggering properties)
        - prefers-reduced-motion support built in
        """
        return {
            # Duration scale: 100/300/500 rule
            "duration_instant":  "100ms",   # button press, toggle, color change
            "duration_fast":     "200ms",   # tooltip, hover states
            "duration_normal":   "300ms",   # menu open, state changes
            "duration_slow":     "500ms",   # accordion, modal, drawer
            "duration_entrance": "600ms",   # page load, hero reveals
            "duration_exit":     "225ms",   # exits ~75% of enter (300ms * 0.75)
            # Exponential easing curves — mimic real physics (friction, deceleration)
            # ease-out: elements entering (decelerates to rest — feels natural)
            "ease_out_quart":  "cubic-bezier(0.25, 1, 0.5, 1)",    # smooth, refined (default)
            "ease_out_quint":  "cubic-bezier(0.22, 1, 0.36, 1)",   # slightly more dramatic
            "ease_out_expo":   "cubic-bezier(0.16, 1, 0.3, 1)",    # snappy, confident
            # ease-in: elements leaving (accelerates away)
            "ease_in_quart":   "cubic-bezier(0.5, 0, 0.75, 0)",
            # ease-in-out: state toggles (there → back)
            "ease_in_out":     "cubic-bezier(0.65, 0, 0.35, 1)",
            # Stagger base for list animations
            "stagger_item":    "50ms",      # per-item delay: calc(var(--i, 0) * 50ms)
        }

    def _generate_elevation(self):
        """Impeccable Spatial: semantic elevation scale.
        Shadows should be subtle — if you can clearly see it, it's too strong.
        Semantic z-index prevents arbitrary stacking context conflicts.
        """
        return {
            # Elevation shadows (subtle — barely perceptible)
            "shadow_1": "0 1px 2px 0 oklch(0% 0 0 / 0.05)",
            "shadow_2": "0 2px 4px -1px oklch(0% 0 0 / 0.08)",
            "shadow_3": "0 4px 8px -2px oklch(0% 0 0 / 0.10)",
            "shadow_4": "0 8px 16px -4px oklch(0% 0 0 / 0.12)",
            # Semantic z-index scale
            "z_base":           "0",
            "z_raised":         "10",
            "z_dropdown":       "100",
            "z_sticky":         "200",
            "z_modal_backdrop": "300",
            "z_modal":          "400",
            "z_toast":          "500",
            "z_tooltip":        "600",
            # Responsive breakpoints (content-driven, not device-driven)
            "bp_sm":  "640px",   # small: most phones landscape
            "bp_md":  "768px",   # medium: tablets
            "bp_lg":  "1024px",  # large: desktop
            "bp_xl":  "1280px",  # extra large
        }
    
    def _generate_shadows(self):
        """Generate shadow tokens for complex UIs"""
        return {
            "sm": "0 1px 2px 0 rgba(0, 0, 0, 0.05)",
            "md": "0 4px 6px -1px rgba(0, 0, 0, 0.1)",
            "lg": "0 10px 15px -3px rgba(0, 0, 0, 0.1)",
            "xl": "0 20px 25px -5px rgba(0, 0, 0, 0.1)"
        }
    
    def _generate_borders(self):
        """Generate border tokens for forms"""
        return {
            "width_thin": "1px",
            "width_medium": "2px",
            "width_thick": "4px",
            "radius_sm": "4px",
            "radius_md": "8px",
            "radius_lg": "12px",
            "radius_full": "9999px"
        }
    
    def _write_tokens_file(self, tokens, context):
        """Write human-readable tokens markdown file"""
        content = f"""# Design Tokens

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  
**Context:** {context['type'].title()} ({context['domain']})  
**Complexity:** {context['complexity'].title()}

"""
        
        # Colors section
        if "colors" in tokens:
            content += "## Colors\n\n"
            for name, value in tokens["colors"].items():
                content += f"- **{name.replace('_', ' ').title()}**: `{value}`\n"
            content += "\n"
            
        # Typography section
        if "typography" in tokens:
            content += "## Typography\n\n"
            typo = tokens["typography"]
            content += f"- **Body Font**: {typo.get('font_family', '')}\n"
            content += f"- **Mono Font**: {typo.get('font_family_mono', '')}\n"
            content += f"- **Rhythm Unit**: {typo.get('rhythm_unit', '')} (line-height base for all spacing)\n\n"
            content += "### Type Scale (rem — respects user browser settings)\n"
            for key, label in [("text_xs","XS — captions"),("text_sm","SM — secondary UI"),
                               ("text_base","BASE — body (WCAG min 1rem)"),("text_lg","LG — subheadings"),
                               ("text_xl","XL — headings"),("text_2xl","2XL — display/hero")]:
                if key in typo:
                    content += f"- **{label}**: `{typo[key]}`\n"
            content += "\n### Line Heights (vertical rhythm)\n"
            for key, label in [("lh_tight","Tight"),("lh_normal","Normal"),("lh_loose","Loose")]:
                if key in typo:
                    content += f"- **{label}**: `{typo[key]}`\n"
            content += "\n"
            
        # Spacing section
        if "spacing" in tokens:
            content += "## Spacing\n\n"
            for name, value in tokens["spacing"].items():
                content += f"- **{name.upper()}**: {value}\n"
            content += "\n"
            
        # Optional sections
        for section in ["shadows", "borders"]:
            if section in tokens:
                content += f"## {section.title()}\n\n"
                for name, value in tokens[section].items():
                    display_name = name.replace('_', ' ').title()
                    content += f"- **{display_name}**: `{value}`\n"
                content += "\n"
                
        content += """## Usage Guidelines

### Implementation
1. Use these tokens consistently across all UI components
2. Avoid hardcoded values - always reference tokens
3. Test color contrast ratios for accessibility
4. Maintain spacing rhythm using the defined scale

### Customization
- Tokens can be customized per theme/brand requirements
- Maintain semantic naming (primary, secondary, etc.)
- Keep consistent proportional relationships

### Tools Integration
- Export to CSS custom properties
- Generate theme files for design tools
- Integrate with component libraries

"""
        
        self.tokens_file.write_text(content, encoding='utf-8')
    
    def _write_css_vars(self, tokens: dict) -> None:
        """Impeccable Typography: emit CSS custom properties with semantic names.
        Includes font-display:swap @font-face for FOUT prevention.
        Spacing tokens derived from vertical rhythm unit.
        """
        typo = tokens.get("typography", {})
        font_family = typo.get("font_family", "'Outfit', 'Helvetica Neue', sans-serif")
        # Extract first font name for @font-face (strip quotes)
        first_font = font_family.split(",")[0].strip().strip("'\"")
        is_google_font = first_font not in (
            "-apple-system", "BlinkMacSystemFont", "Segoe UI", "system-ui",
            "Arial", "Helvetica Neue", "Georgia", "Arial Black",
        )

        lines = []
        # Impeccable Web Font Loading:
        # 1. font-display:swap prevents FOIT (invisible text)
        # 2. Fallback @font-face with size-adjust/ascent-override minimizes layout shift (FOUT)
        if is_google_font:
            # Fallback metrics approximate the web font's metrics to reduce CLS
            lines += [
                f"/* Impeccable: font-display:swap + fallback metrics to minimize layout shift */",
                f"@font-face {{",
                f"  font-family: '{first_font}';",
                f"  src: local('{first_font}');",
                f"  font-display: swap;",
                f"}}",
                f"@font-face {{",
                f"  font-family: '{first_font}-Fallback';",
                f"  src: local('Arial');",
                f"  size-adjust: 105%;       /* scale fallback x-height to match web font */",
                f"  ascent-override: 90%;    /* match ascender height */",
                f"  descent-override: 20%;   /* match descender depth */",
                f"  line-gap-override: 10%;  /* match line spacing */",
                f"}}",
                "",
            ]

        lines.append(":root {")
        # Color tokens — skip _roles metadata key
        for k, v in tokens.get("colors", {}).items():
            if k.startswith("_"):
                continue
            lines.append(f"  --color-{k.replace('_', '-')}: {v};")
        # Dark mode surface hierarchy (depth via lighter surfaces, not shadows)
        lines.append("  /* 60-30-10: background=60%, text/border=30%, primary=10% */")

        # Spacing tokens derived from vertical rhythm
        rhythm = typo.get("rhythm_unit", "1.5rem")
        spacing = tokens.get("spacing", {})
        for k, v in spacing.items():
            lines.append(f"  --space-{k}: {v};")
        lines.append(f"  --rhythm: {rhythm};  /* vertical rhythm base unit */")

        # Semantic typography tokens (--text-body not --font-size-16)
        if font_family:
            # Include fallback font in stack for layout shift prevention
            if is_google_font:
                fallback_stack = f"{font_family.rstrip()}, '{first_font}-Fallback'"
            else:
                fallback_stack = font_family
            lines.append(f"  --text-body-font: {fallback_stack};")
        if typo.get("font_family_mono"):
            lines.append(f"  --text-mono-font: {typo['font_family_mono']};")
        # Fixed rem scale for app UI (Impeccable: no fluid type in dashboards/data-dense UI)
        for key in ("text_xs", "text_sm", "text_base", "text_lg", "text_xl"):
            if key in typo:
                lines.append(f"  --{key.replace('_', '-')}: {typo[key]};")
        # Fluid type for display/hero heading only (marketing/content pages)
        # clamp(min, preferred, max): scales with viewport, never collapses to 0
        if "text_2xl" in typo:
            base_val = typo["text_2xl"]  # e.g. "2.37rem"
            try:
                base_num = float(base_val.replace("rem", ""))
                min_val  = round(base_num * 0.65, 3)  # ~65% at smallest viewport
                max_val  = round(base_num * 1.4, 3)   # ~140% at largest viewport
                lines.append(f"  --text-2xl: clamp({min_val}rem, {round(base_num * 0.5, 3)}rem + 3vw, {max_val}rem);  /* fluid: heading only */")
            except ValueError:
                lines.append(f"  --text-2xl: {typo['text_2xl']};")
        for key in ("lh_tight", "lh_normal", "lh_loose"):
            if key in typo:
                lines.append(f"  --{key.replace('_', '-')}: {typo[key]};")
        for key in ("ls_tight", "ls_normal", "ls_wide"):
            if key in typo:
                lines.append(f"  --{key.replace('_', '-')}: {typo[key]};")
        for key in ("weight_normal", "weight_medium", "weight_bold"):
            if key in typo:
                lines.append(f"  --{key.replace('_', '-')}: {typo[key]};")
        for k, v in tokens.get("shadows", {}).items():
            lines.append(f"  --shadow-{k}: {v};")
        for k, v in tokens.get("borders", {}).items():
            lines.append(f"  --border-{k.replace('_', '-')}: {v};")
        # Elevation: semantic shadows + z-index scale + breakpoints
        for k, v in tokens.get("elevation", {}).items():
            lines.append(f"  --{k.replace('_', '-')}: {v};")
        lines.append("}")
        # Dark mode: surface hierarchy via lightness, not shadows (Impeccable)
        dark = self._DARK_SURFACES
        lines += [
            "",
            "/* Impeccable dark mode: depth via lighter surfaces, not shadows */",
            ":root[data-theme=\"dark\"] {",
            f"  --color-background: {dark['surface_1']};",
            f"  --color-surface:    {dark['surface_2']};",
            f"  --color-surface-3:  {dark['surface_3']};",
            f"  --color-text:       {dark['text']};",
            f"  --color-text-muted: {dark['text_muted']};",
            f"  --color-border:     {dark['border']};",
            "  --weight-normal: 350;  /* reduce font weight on dark bg */",
            "}",
        ]
        lines += [
            "",
            "/* Impeccable OpenType features */",
            "body { font-kerning: normal; }",
            ".tabular-nums { font-variant-numeric: tabular-nums; }",
            ".fractions { font-variant-numeric: diagonal-fractions; }",
            "abbr { font-variant-caps: all-small-caps; }",
            "code, pre { font-variant-ligatures: none; }",
            ".prose { max-width: 65ch; line-height: var(--lh-loose, 1.75); }",
        ]
        # Motion tokens: duration scale + exponential easing curves
        motion = tokens.get("motion", {})
        if motion:
            lines += ["", "/* Impeccable Motion: 100/300/500 rule + exponential easing */",
                      ":root {"]
            for k, v in motion.items():
                lines.append(f"  --{k.replace('_', '-')}: {v};")
            lines.append("}")
            lines += [
                "",
                "/* Impeccable: prefers-reduced-motion — required (35% of adults 40+ affected) */",
                "@media (prefers-reduced-motion: reduce) {",
                "  *, *::before, *::after {",
                "    animation-duration: 0.01ms !important;",
                "    transition-duration: 0.01ms !important;",
                "    animation-iteration-count: 1 !important;",
                "  }",
                "}",
                "/* Stagger: animation-delay: calc(var(--i, 0) * var(--stagger-item, 50ms)) */",
                "/* Accordion: grid-template-rows 0fr->1fr (not height) */",
                ".accordion-content { display: grid; grid-template-rows: 0fr; transition: grid-template-rows var(--duration-normal, 300ms) var(--ease-out-quart, cubic-bezier(0.25,1,0.5,1)); }",
                ".accordion-content.open { grid-template-rows: 1fr; }",
                ".accordion-content > * { overflow: hidden; }",
            ]
        # Responsive: mobile-first base + pointer/hover queries + safe-area
        lines += [
            "",
            "/* Impeccable Responsive: mobile-first base styles */",
            "/* Safe area: handle notch, rounded corners, home indicator */",
            "body {",
            "  padding-top: env(safe-area-inset-top);",
            "  padding-bottom: env(safe-area-inset-bottom);",
            "  padding-left: env(safe-area-inset-left);",
            "  padding-right: env(safe-area-inset-right);",
            "}",
            "",
            "/* Pointer queries: detect input method, not just screen size */",
            "@media (pointer: coarse) {",
            "  /* Touch: larger tap targets */",
            "  .btn { padding: 0.75rem 1.25rem; min-height: 2.75rem; }",
            "}",
            "@media (hover: none) {",
            "  /* Touch: no hover states — use :active instead */",
            "  .card:hover { transform: none; }",
            "}",
            "@media (hover: hover) and (pointer: fine) {",
            "  /* Mouse: enable hover interactions */",
            "  .card:hover { box-shadow: var(--shadow-3, 0 4px 8px -2px oklch(0% 0 0 / 0.10)); }",
            "}",
        ]

        css_file = self.feature_dir / "design.tokens.css"
        css_file.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def _write_system_file(self, tokens, brand_variants=None):
        """Write structured design system JSON (6.4.1 includes brand variants)."""
        system_data = {
            "version": "1.0",
            "generated": datetime.now().isoformat(),
            "enterprise_tier": self.tier_name,
            "tokens": tokens,
            "brand_variants": brand_variants or [],
            "metadata": {
                "categories": list(tokens.keys()),
                "total_tokens": sum(len(v) for v in tokens.values()),
                "variant_count": len(brand_variants) if brand_variants else 0,
            }
        }
        self.system_file.write_text(json.dumps(system_data, indent=2), encoding='utf-8')
    
    def _error_result(self, message):
        """Return error result"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "ERROR",
            "error": message
        }

def main():
    """Main entry point"""
    if len(sys.argv) > 1:
        feature_dir = sys.argv[1]
    else:
        feature_dir = os.environ.get('VISION_FEATURE_DIR', '.')
    enterprise_tier = sys.argv[2] if len(sys.argv) > 2 else os.environ.get('VISION_ENTERPRISE_TIER', 'startup')
    
    if not os.path.exists(feature_dir):
        print(f"Error: Feature directory not found: {feature_dir}")
        sys.exit(1)
    
    generator = DesignTokensGenerator(feature_dir, enterprise_tier)
    result = generator.generate()
    
    print(f"Design Tokens Generation Complete")
    print(f"Status: {result.get('status', 'ERROR')}")
    
    status = result.get('status', 'ERROR')
    if status in ('SUCCESS', 'PENDING_APPROVAL'):
        print(f"Tokens Generated: {result.get('tokens_generated', 0)}")
        print(f"Categories: {', '.join(result.get('categories', []))}")
        print(f"Context: {result.get('context_type', 'general')}")
        print(f"Enterprise Tier: {result.get('enterprise_tier', 'startup')}")
        print(f"Brand Variants: {result.get('brand_variants', 0)}")
        if result.get('approval_pending'):
            print("[6.4.4] Approval required — queued in design-approval-queue.json")
        if result.get('audit_entries'):
            print(f"[6.4.5] Audit entries recorded: {result.get('audit_entries')}")
    else:
        print(f"Error: {result.get('error', 'Unknown error')}")
        
    return 0 if result.get('status') == 'SUCCESS' else 1

if __name__ == "__main__":
    sys.exit(main())