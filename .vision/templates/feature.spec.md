# {{FEATURE_NAME}}

## Title
{{TITLE}} — {{SUBTITLE}}

## Purpose
{{PURPOSE_2_3_SENTENCES_BUSINESS_VALUE}}

## Problem Statement
**Problem:** {{PROBLEM}}
**Market Size:** {{MARKET_SIZE}}
**Current Pain Points:**
- {{PAIN_1}}
- {{PAIN_2}}
- {{PAIN_3}}

## Goals
- Primary: {{PRIMARY_KPI}}
- Secondary: {{SECONDARY_KPI}}
- KPI: Measured weekly via Prometheus dashboard

## Competitive
| Competitor | Strength | Weakness | Our Advantage |
|------------|----------|----------|---------------|
| {{COMP_1}} | {{STR_1}} | {{WEAK_1}} | {{ADV_1}} |
| {{COMP_2}} | {{STR_2}} | {{WEAK_2}} | {{ADV_2}} |
| {{COMP_3}} | {{STR_3}} | {{WEAK_3}} | {{ADV_3}} |

**Unique Value Proposition:** {{UVP}}

## Target Users
### Persona 1: {{PERSONA_1}}
- **Role:** {{ROLE_1}}
- **Goal:** {{GOAL_1}}
- **Pain:** {{PAIN_P1}}

### Persona 2: {{PERSONA_2}}
- **Role:** {{ROLE_2}}
- **Goal:** {{GOAL_2}}
- **Pain:** {{PAIN_P2}}

## User Stories
### Story 1
**As a** {{USER_TYPE_1}} **I want to** {{ACTION_1}} **so that** {{BENEFIT_1}}
- Acceptance: {{AC_1}}

### Story 2
**As a** {{USER_TYPE_2}} **I want to** {{ACTION_2}} **so that** {{BENEFIT_2}}
- Acceptance: {{AC_2}}

### Story 3
**As a** {{USER_TYPE_3}} **I want to** {{ACTION_3}} **so that** {{BENEFIT_3}}
- Acceptance: {{AC_3}}

## Requirements
### P0 — Must Have
- [ ] {{REQ_P0_1}}
- [ ] {{REQ_P0_2}}
- [ ] {{REQ_P0_3}}
- [ ] {{REQ_P0_4}}
- [ ] {{REQ_P0_5}}

### P1 — Should Have
- [ ] {{REQ_P1_1}}
- [ ] {{REQ_P1_2}}
- [ ] {{REQ_P1_3}}

### P2 — Nice to Have
- [ ] {{REQ_P2_1}}
- [ ] {{REQ_P2_2}}

## Success Criteria
| Metric | Target | World-Class |
|--------|--------|-------------|
| {{METRIC_1}} | {{TARGET_1}} | {{WC_1}} |
| {{METRIC_2}} | {{TARGET_2}} | {{WC_2}} |
| Uptime | 99.9% | 99.99% |
| API Response (p99) | <200ms | <50ms |
| Test Coverage | 80% | 95% |

## Tech Stack
| Layer | Technology | Reason |
|-------|-----------|--------|
| Backend | {{BACKEND}} | {{REASON_1}} |
| Frontend | {{FRONTEND}} | {{REASON_2}} |
| Database | {{DATABASE}} | {{REASON_3}} |
| Deployment | Docker + GitHub Actions | Container standard |
| Monitoring | Prometheus + Grafana | Observability |

## Data Model
```
{{ENTITY_1}}: id (uuid), {{FIELDS_1}}, created_at, updated_at
{{ENTITY_2}}: id (uuid), {{FIELDS_2}}, created_at
Relationships: FK indexed, soft delete pattern
```

## API Contract
```
POST   /auth/register    — user registration
POST   /auth/login       — JWT token issue
GET    /{{RESOURCE}}     — list (paginated)
POST   /{{RESOURCE}}     — create
GET    /{{RESOURCE}}/{id} — detail
PUT    /{{RESOURCE}}/{id} — update
DELETE /{{RESOURCE}}/{id} — delete
GET    /health           — health check
GET    /metrics          — Prometheus metrics
Auth: JWT Bearer, Error: {"error": "msg", "detail": "..."} HTTP 4xx/5xx
```

## System Architecture
```
Client → API Gateway → FastAPI App → PostgreSQL
                    ↓
              Prometheus /metrics → Grafana
```
**Components:**
- **API Layer:** FastAPI with JWT auth, CORS, rate limiting, X-Request-ID
- **Data Layer:** PostgreSQL with indexed FK columns
- **Observability:** prometheus-fastapi-instrumentator + alerting rules

## Security
**Authentication:** JWT (Access 60min) + HMAC-SHA256
**Authorization:** Role-based (user/admin)
**Data Encryption:** TLS in-transit, bcrypt/sha256 at-rest
**Checklist:**
- [ ] SQL Injection prevention (ORM/parameterized)
- [ ] Rate limiting (1000 req/min per IP)
- [ ] Secrets via environment variables
- [ ] CORS configured
- [ ] OWASP Top 10 addressed

## Performance Targets
| Scenario | Concurrent Users | Response Time | Throughput |
|----------|-----------------|---------------|------------|
| Normal | {{NORMAL_USERS}} | <100ms | {{NORMAL_RPS}} RPS |
| Peak | {{PEAK_USERS}} | <500ms | {{PEAK_RPS}} RPS |

**Scalability:** Kubernetes HPA (CPU 70% threshold)

## Observability
- **Metrics:** /metrics (Prometheus) — requests/sec, latency p95, error rate
- **Alerts:** HighErrorRate (>5% 5xx), SlowResponse (p95 >500ms)
- **Logging:** X-Request-ID per request, structured JSON
- **Dashboard:** Grafana real-time KPI

## Risks
| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| {{RISK_1}} | {{PROB_1}} | {{IMP_1}} | {{MIT_1}} |
| {{RISK_2}} | {{PROB_2}} | {{IMP_2}} | {{MIT_2}} |
| {{RISK_3}} | {{PROB_3}} | {{IMP_3}} | {{MIT_3}} |

## Business Value
**Revenue Model:** {{REVENUE_MODEL}}
| Year | Users | Revenue | Cost | ROI |
|------|-------|---------|------|-----|
| Y1 | {{Y1_U}} | {{Y1_R}} | {{Y1_C}} | {{Y1_ROI}} |
| Y2 | {{Y2_U}} | {{Y2_R}} | {{Y2_C}} | {{Y2_ROI}} |

**Break-even:** {{BREAKEVEN}}
**Competitive Advantage:** {{COMPETITIVE_ADVANTAGE}}
