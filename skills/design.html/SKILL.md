# design.html

**Purpose:** DESIGN.md → production-ready React DesignSystem component.
gstack /design-html equivalent for Vision OS (React-native, not Pretext).

**Inputs:**
- `feature_dir/DESIGN.md` (from design.consultation)
- `feature_dir/design-consultation-report.json` (chosen_variant tokens)
- `feature_dir/design.tokens.css` (from design.tokens skill)

**Outputs:**
- `feature_dir/code/frontend/src/DesignSystem.jsx` — token-driven component library
- `feature_dir/code/frontend/src/DesignSystem.css` — CSS custom properties
- `feature_dir/design-html-report.json`

**Gate Criteria:** gate_pass=True always (generator skill)

**What it does:**
1. Parses DESIGN.md for typography, color, spacing, motion decisions
2. Reads chosen_variant from design-consultation-report.json
3. Generates DesignSystem.jsx with: ThemeProvider, tokens object, Typography, ColorPalette, SpacingScale, MotionTokens
4. Generates DesignSystem.css with all CSS custom properties
5. Generates usage example in README format

**Used by:** code.frontend (imports DesignSystem), design.live-review (audits against it)
**Feeds from:** design.consultation (DESIGN.md), design.tokens (design.tokens.css)
