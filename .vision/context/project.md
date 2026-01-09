# VisionStudioOS — Project Context

## Purpose
VisionStudioOS (Studio OS) is a portable, AI-first development operating system that standardizes:

PRD → Architecture → Tasks → Implementation → Tests → Release

across any stack, any IDE, and any AI model provider.

## MVP (Day 1–7)
**Feature Pack Generator**

Given a single PRD (`feature.spec.md`), the OS generates:
- `feature.tasks.md` (parallel-ready task decomposition)
- ADRs (architecture decisions)
- Minimal scaffold (directories + entry files)
- Required checklist/runbook updates

## Non-Goals (Day 1–7)
- Not a full autonomous agent runtime
- Not a monolithic framework
- Not a CI/CD product

## Principles
- LLM-First (explicit, flat, regenerable)
- Skill-First (roles persist, skills evolve)
- Portability-First (cloud / model / IDE neutral)
- Quality Engine (gates + checklists + update loops)
