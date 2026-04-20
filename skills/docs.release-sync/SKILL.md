# docs.release-sync

**Category:** Documentation  
**Version:** 1.0  
**Philosophy:** Stale docs are lies. Sync after every pipeline completion.

## Purpose
After pipeline completes, cross-reference all documentation files against
the pipeline report and auto-update stale references.

## Inputs
- `pipeline-report.json` — pipeline results (required)
- `feature.spec.md` — PRD
- `docs/roadmap.md` — project roadmap
- `docs/architecture.md` — system architecture

## Outputs
- `docs-sync-report.json` — files checked, updates made, gate_pass bool

## What It Updates
- Skill counts in README/architecture docs
- Feature directory listings
- Command references (if paths changed)
- Version numbers (if pipeline_success=True)
- Stale TODO markers (marks completed items)

## What It Does NOT Touch
- Immutable contracts (`docs/contracts/`)
- Release notes (`docs/releases/`)
- Any file outside standard structure

## Gate Criteria
- All checked docs have no stale skill counts
- No broken file path references in docs
