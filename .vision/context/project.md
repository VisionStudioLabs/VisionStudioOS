# VisionStudioOS — Project Context

## Purpose
VisionStudioOS (Studio OS) is a portable, AI-first development operating system that standardizes:
PRD → Architecture → Tasks → Implementation → Tests → Release
across any stack, any IDE, and any model provider.

## MVP (Day 1–7)
Feature Pack Generator:
Given a single PRD (feature.spec.md), generate:
- tasks (feature.tasks.md)
- ADRs (decisions)
- scaffold (directories/files) with minimal working stubs
- checklists/runbooks updates where needed

## Non-Goals (Day 1–7)
- Not a full agent runtime
- Not a monolithic framework that locks stacks
- Not a full CI/CD product

## Principles
- LLM-first: explicit, flat, regenerable
- Skill-first: roles persist, skills evolve
- Portability-first: cloud/model/IDE neutral
- Quality Engine: gates + checklists + update loop
