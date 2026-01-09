# Architecture Snapshot

## Layers

### 1. Studio OS Layer (`.vision/`)
- rules, context, runbooks, templates, checks, scripts
- `vision-gate` as the quality boundary

### 2. Project Layer (repo root)
- product code (any stack)
- features generated as Feature Packs

## Portability Strategy
- No cloud SDKs in core logic
- Infra isolated behind adapters (PAL: Provider Abstraction Layer)
- OS must survive cloud / model / IDE changes
