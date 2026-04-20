# dev.eng-review

**Category:** Development  
**Version:** 1.0  
**Philosophy:** Make the idea buildable. Diagrams force hidden assumptions into the open.

## Purpose
Eng Manager mode — lock in architecture, data flow, failure modes, and edge cases
before a single line of code is written. Generates ASCII architecture diagrams
from PRD to make hand-wavy planning impossible.

## Inputs
- `feature.spec.md` — PRD (required)
- `context.analysis.json` — domain context (optional)

## Outputs
- `dev.eng-review.json` — architecture decisions, failure modes, edge cases, gate_pass
- Appends architecture diagram section to `dev.scaffold.md` if it exists

## What It Produces (gstack /plan-eng-review)

### 1. Architecture Diagram (ASCII)
Forces the system boundary to be explicit:
- Which components exist
- Which calls are synchronous vs async
- Where the data lives

### 2. Data Flow Analysis
- Entry point → processing → persistence → response
- Background job boundaries
- Cache invalidation points

### 3. Failure Mode Matrix
For each critical path:
- What happens if step N succeeds but step N+1 fails?
- Is the failure detectable?
- Is it recoverable without data loss?

### 4. Edge Case Checklist
- Concurrent requests on same resource
- Empty state / first-time user
- Partial failure (external API down)
- Data at scale (1M rows, 10K concurrent)

### 5. Trust Boundary Map
- What data comes from the client?
- What is validated vs trusted?
- Where are the privilege escalation risks?

## Gate Criteria
- Architecture diagram present
- At least 3 failure modes documented
- Trust boundaries explicitly defined
- score >= 70/100
