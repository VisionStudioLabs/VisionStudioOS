# AI Model Strategy — Vision OS

**Version:** v1.0  
**Status:** Active  
**Last Updated:** 2026-06-30

---

## Primary Model

**Claude-3.5 Sonnet** — All stages (text analysis, visual analysis, benchmark discovery)

| Task | Model | Fallback |
|------|-------|---------|
| PRD analysis | Claude-3.5 Sonnet | GPT-4 |
| Visual/design analysis | Claude-3.5 Sonnet | GPT-4V |
| Benchmark discovery | Claude-3.5 Sonnet | Perplexity Pro |
| Budget mode | Gemini Pro | LLaVA-1.6 (free) |

---

## Execution Modes

**Premium** — Claude-3.5 Sonnet all stages → 99/100 quality, ~$5-10/feature  
**Balanced** — Claude-3.5 Sonnet (critical) + Gemini Pro (auxiliary) → 97/100, ~$2-5/feature  
**Budget** — Gemini Pro + LLaVA-1.6 → 92/100, ~$0.5-1/feature

Default: **Balanced**

---

## Loop Configuration

All 15 pipeline stages use quality loops:

```yaml
documents:
  prd:     { max_iterations: 2, quality_gate: 90 }
  design:  { max_iterations: 3, quality_gate: 95 }
  default: { max_iterations: 1, quality_gate: 85 }
code:
  default: { max_iterations: 2, quality_gate: 90 }
global:
  max_total_iterations: 5
  quality_gate_overall: 95
```

---

## Vision OS Principle
Vision OS operates at **$0 token cost** via IDE built-in AI (rules-based).  
This strategy applies when external AI APIs are explicitly invoked by pipeline scripts.
