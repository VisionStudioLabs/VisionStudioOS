# design.consultation

**Category:** Design  
**Version:** 1.0  
**Philosophy:** Coherence is table stakes. Deliberate creative risks are the goal.

## Purpose
Design Partner mode — build a complete design system from scratch.
Analyzes the domain landscape, proposes safe choices AND creative risks,
generates DESIGN.md as the project's design source of truth.

## Inputs
- `feature.spec.md` — PRD (required)
- `context.analysis.json` — domain context (optional)

## Outputs
- `DESIGN.md` — complete design system (typography, color, spacing, motion)
- `design-consultation-report.json` — gate_pass, design decisions, risks taken

## What It Produces (gstack /design-consultation)

### 1. Domain Landscape Analysis
- What do competitors in this space look like?
- What are the visual conventions everyone follows?
- Which conventions are worth breaking?

### 2. Design System Proposal
- Aesthetic direction (1 sentence)
- Typography: 2-3 fonts with specific roles (display/body/mono)
- Color palette: OKLCH-based, 60-30-10 rule
- Spacing: 4px base scale
- Motion: functional-only or expressive

### 3. Safe Choices vs Creative Risks
- SAFE: choices that keep you literate in your category
- RISK: choices that give your product its own face
- Every risk has a rationale

### 4. DESIGN.md Output
Written to feature directory as design source of truth.
All future design work references this file.

## Gate Criteria
- DESIGN.md generated
- At least 1 creative risk proposed
- Typography + color + spacing all defined
- score >= 80/100
