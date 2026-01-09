# Architecture Snapshot

## Layers
1) OS Layer (.vision/)
- rules, context, runbooks, templates, checks, scripts
- vision gate as quality boundary

2) Project Layer (repo root)
- product code (any stack)
- features generated as packs

## Portability Strategy
- Prefer infra isolation (later: /infra) and provider adapters (PAL).
- Avoid direct cloud SDK usage in core app logic.
