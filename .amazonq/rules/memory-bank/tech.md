# Vision OS — Technology Stack

## Languages
| Language | Usage |
|----------|-------|
| Python 3.11+ | Pipeline engine, all skills, CLI, analyzers, gate |
| TypeScript 5.3 | VSCode extension (`extensions/vscode-vision/`) |
| Bash | `vision-gate.sh`, `install.sh`, `pre-push` hook |
| YAML | Role/skill definitions, plugin configs, execution policy |
| Jinja2 (`.j2`) | Code generation templates in `skills/code.*/templates/` |

## Production Dependencies (`requirements.txt`)
```
fastapi==0.104.1          # Generated backend framework
uvicorn[standard]==0.24.0 # ASGI server
sqlalchemy==2.0.23        # ORM
psycopg2-binary==2.9.9    # PostgreSQL driver
pydantic==2.5.0           # Data validation
python-multipart==0.0.6   # Form data support
python-jose[cryptography]==3.3.0  # JWT
passlib[bcrypt]==1.7.4    # Password hashing
redis==5.0.1              # Cache/session
pytest==7.4.3             # Testing
pytest-asyncio==0.21.1    # Async test support
httpx==0.25.2             # HTTP client (TestClient)
alembic==1.13.0           # DB migrations
```

## Dev Tool Dependencies (`requirements-tools.txt`)
```
# Code Quality
pylint>=3.0.0, mypy>=1.8.0, bandit>=1.7.6, radon>=6.0.1

# Auto-Fix
black>=24.0.0, isort>=5.13.0, autopep8>=2.0.4, autoflake>=2.2.1

# Testing
pytest>=8.0.0, pytest-cov>=4.1.0, pytest-xdist>=3.5.0

# Security
safety>=3.0.0, pip-audit>=2.6.0

# Performance
locust>=2.20.0
```

## VSCode Extension Dependencies (`extensions/vscode-vision/package.json`)
```json
{
  "devDependencies": {
    "@types/node": "^20.10.0",
    "@types/vscode": "^1.85.0",
    "@vscode/vsce": "^2.22.0",
    "typescript": "^5.3.0"
  },
  "dependencies": {
    "vscode-languageclient": "^9.0.1",
    "vscode-languageserver": "^9.0.1",
    "vscode-languageserver-textdocument": "^1.0.12"
  }
}
```

## Generated Code Stack (per domain)
| Layer | Technology |
|-------|-----------|
| Backend | FastAPI (default) / Django (enterprise) / Express (Node.js) |
| Frontend | React (default) / Vue / Angular |
| Database | PostgreSQL (default) / MongoDB |
| Deployment | Docker + docker-compose (no `version:` key — Compose v2+) |
| Monitoring | Prometheus + Grafana + alerting_rules.yml |
| CI/CD | GitHub Actions |

## Key Python Modules
| Module | Purpose |
|--------|---------|
| `pipeline.py` | `WorldClassPipeline` — 15-stage orchestration |
| `gate.py` | `VisionGate` — quality enforcement |
| `design-loop.py` | `UltimateDesignLoopV4`, `WorldClassBenchmarkEngine` |
| `mechanisms.py` | `QualityGate`, `SmartRollback`, `ProgressiveImprovement`, `ExplainableAI`, `BenchmarkSystem` |
| `context-analyzer.py` | `UniversalContextAnalyzer` — domain detection + component extraction |
| `autofix.py` | `IntelligentAutoFix` — code/security/test/deployment fixes |
| `plugin_system.py` | `PluginSystem` — YAML-driven tool execution |
| `unified-orchestrator-v2.py` | `VisionOrchestrator` — 6-mode async orchestration |
| `vision.py` (bin) | CLI commands: new-feature(+6.1.79 YC reframe), auto, normalize, run-pipeline, gate, status(Review Readiness Dashboard), retro(+batting avg+git history), canary, learn(+confidence decay 6.1.87), autoplan, ship, investigate, benchmark, guard, design-consult, multi |

## Development Commands

### Feature Lifecycle
```bash
# Create new feature with auto-filled PRD
python .vision/bin/vision.py new-feature FEAT-001 my-feature --desc "description"

# Full flow: normalize + 15-stage pipeline
python .vision/bin/vision.py auto features/FEAT-001-my-feature

# PRD normalize only
python .vision/bin/vision.py normalize features/FEAT-001-my-feature

# Run pipeline directly
python .vision/bin/vision.py run-pipeline features/FEAT-001-my-feature

# Quality gate
bash .vision/scripts/vision-gate.sh
python .vision/scripts/gate.py features/FEAT-001-my-feature

# Show all features status (Review Readiness Dashboard)
python .vision/bin/vision.py status

# gstack Sprint commands
python .vision/bin/vision.py autoplan features/FEAT-001-my-feature
python .vision/bin/vision.py design-consult features/FEAT-001-my-feature
python .vision/bin/vision.py investigate features/FEAT-001-my-feature
python .vision/bin/vision.py benchmark features/FEAT-001-my-feature
python .vision/bin/vision.py ship features/FEAT-001-my-feature
python .vision/bin/vision.py canary features/FEAT-001-my-feature --url http://localhost:8000
python .vision/bin/vision.py retro
python .vision/bin/vision.py retro --global
python .vision/bin/vision.py learn list
python .vision/bin/vision.py learn decay
python .vision/bin/vision.py learn prune --drop-learned-below 10
python .vision/bin/vision.py guard check "rm -rf /data"
python .vision/bin/vision.py guard freeze src/billing
python .vision/bin/vision.py multi features/FEAT-001 features/FEAT-002
```

### Testing
```bash
# Run tests for a feature
python .vision/scripts/test-local.py features/FEAT-001-my-feature

# Run with coverage
pytest features/FEAT-001-my-feature/tests/ --cov=features/FEAT-001-my-feature/code/backend -v

# Auto-fix issues
python .vision/scripts/autofix.py features/FEAT-001-my-feature
```

### VSCode Extension
```bash
cd extensions/vscode-vision
npm install
npm run compile      # TypeScript compile
npm run watch        # Watch mode
npm run package      # Build .vsix
```

## Configuration Files
| File | Purpose |
|------|---------|
| `.vision/vision.config.yaml` | Gate checks, secret patterns, portability rules |
| `.vision/execution/policy.yaml` | Execution safety: network deny, sandbox, approval rules |
| `.vision/execution/backends.yaml` | Execution backend registry |
| `.vision/config/process-flow.yaml` | 6-level automation flow (Manual → Full Autonomous) |
| `.vision/config/hybrid.yaml` | Hybrid execution mode config |
| `.editorconfig` | Editor settings (indent, charset, line endings) |
| `.env.example` | Environment variable template |

## Environment Variables (`.env.example`)
Key variables used by generated services:
- `DATABASE_URL` — PostgreSQL connection string
- `JWT_SECRET_KEY` — JWT signing secret
- `REDIS_URL` — Redis connection string
- `STRIPE_SECRET_KEY` — Payment integration (payment domain)
- `ALLOWED_ORIGINS` — CORS allowed origins

## Portability Rules
Blocked imports (from `vision.config.yaml`):
- `aws-sdk`, `@aws-sdk/`, `boto3`
- `google-cloud-`, `@google-cloud/`
- `azure-`, `@azure/`

These are blocked to ensure the system is not locked to any cloud provider.
