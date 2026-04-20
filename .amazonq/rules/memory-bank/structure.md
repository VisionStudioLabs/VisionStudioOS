# Vision OS — Project Structure

## Root Layout
```
VisionStudioOS/
├── .amazonq/rules/          # Amazon Q AI rules + memory bank
├── .github/workflows/       # CI/CD: ci-cd.yml, production-deploy.yml, vision-gate.yml
├── .vision/                 # Runtime engine (scripts, config, data, agents)
├── deployment/              # Production config, monitoring dashboard, security hardening
├── docs/                    # Architecture, roadmap, contracts, design system docs
├── examples/case-studies/   # Enterprise & gaming platform case studies
├── extensions/vscode-vision/ # VSCode extension v0.1.0
├── features/                # Feature implementations (FEAT-<ID>-<slug>/)
├── skills/                  # 73 skill directories (all complete)
├── sprints/                 # Sprint requirement files (vision sprint-init으로 생성)
├── .ai-rules.md             # AI rules for all IDEs
├── .cursorrules             # Cursor-specific rules
├── .env.example             # Environment variable template
├── requirements.txt         # Production deps (FastAPI, SQLAlchemy, Pydantic, etc.)
└── requirements-tools.txt   # Dev tools (pylint, mypy, bandit, black, etc.)
```

## .vision/ Runtime Engine
```
.vision/
├── agents/
│   ├── roles/               # 10 YAML role definitions (orchestrator, planner, designer, developer,
│   │                        #   tester, securer, operator, approver, documenter, pipeline.pdd)
│   └── skills/              # 9 stub YAML skill definitions
├── bin/
│   └── vision.py            # CLI: new-feature, auto, normalize, run-pipeline, gate, status,
│                            #      retro, canary, learn, autoplan, ship, investigate, benchmark,
│                            #      guard, design-consult, multi (gstack Sprint full set)
├── cache/                   # design-ultimate/, loop-system/ (runtime artifacts)
├── checks/                  # checklist.shipped.md, template.shipped.md
├── config/
│   ├── design-benchmarks.json    # Domain-specific design benchmarks
│   ├── domains-50-ultimate.json  # 50 domain definitions
│   ├── hybrid.yaml               # Hybrid execution config
│   └── process-flow.yaml         # 6-level automation flow config
├── context/                 # architecture.md, boundaries.md, decisions.md, glossary.md, project.md
│   └── relevance-scorer.py  # Context relevance scoring
├── core/                    # Reserved for future runtime modules (.gitkeep)
├── data/
│   ├── curation-index.json  # Single source of truth for design curation
│   ├── dribbble-trends.json # 29 trend tags
│   └── oss-patterns.json    # 185 measured OSS patterns
├── execution/
│   ├── backends.yaml        # Execution backend registry
│   └── policy.yaml          # Execution safety policy
├── hooks/                   # install.sh, pre-push git hook
├── learn/
│   ├── design-knowledge.json # Design pattern learning history
│   └── knowledge.json        # Pipeline execution history + patterns
├── orchestrator/
│   └── unified-orchestrator-v2.py  # 6-mode orchestrator (Manual→Full Autonomous)
├── plugins/
│   ├── code-quality/        # mypy.plugin.yaml, pylint.plugin.yaml
│   ├── design/              # lighthouse.plugin.yaml
│   └── security/            # bandit.plugin.yaml, safety.plugin.yaml
├── rules/quality.md         # Quality standards
├── runbooks/dev.md          # Developer runbook
├── runs/                    # Execution evidence (run_id directories)
├── schemas/
│   └── gate.report.schema.json
├── scripts/
│   ├── analyzers/           # code-analyzer.py, design-analyzer.py, prd-analyzer.py, security-analyzer.py
│   ├── autofix.py           # Intelligent auto-fix (black/isort/autopep8/autoflake)
│   ├── benchmark.py         # Delegates to design-loop.WorldClassBenchmarkEngine
│   ├── context-analyzer.py  # Universal domain context analyzer
│   ├── design-loop.py       # UltimateDesignLoopV4 — 5-stage design scoring
│   ├── gate.py              # VisionGate — quality enforcement
│   ├── mechanisms.py        # QualityGate, SmartRollback, ProgressiveImprovement, ExplainableAI, BenchmarkSystem
│   ├── pipeline.py          # WorldClassPipeline — 15-stage execution engine
│   ├── plugin_system.py     # YAML-based plugin executor
│   ├── test-local.py        # Local pytest runner
│   └── vision-gate.sh       # Bash gate: env/secrets/format/portability/skill-structure/contracts
├── templates/
│   └── feature.spec.md      # PRD template with {{PLACEHOLDER}} substitution
├── tests/prd-normalize/     # 15 PRD normalization test cases
└── vision.config.yaml       # Gate config: enabled checks, secret patterns, portability rules
```

## skills/ Directory (73 dirs, all complete)
Each skill follows the standard package: `SKILL.md` + `policy.yaml` + `scripts/` + `tests/`

| Category | Skills |
|----------|---------|
| PRD & Planning | `prd.normalize`, `prd.generate` |
| Tasks | `tasks.generate` |
| Design | `design.tokens`, `design.generator`, `design.curation`, `design.map`, `design.i18n`, `design.trend-learning`, `design.validator`, `design.plan-review`, `design.consultation`, `design.live-review` |
| Dev | `dev.scaffold`, `dev.scaffold.advanced`, `dev.checklist`, `dev.code-review`, `dev.eng-review` |
| Code Gen | `code.backend`, `code.frontend`, `code.database`, `code.deployment` |
| Test | `test.plan`, `test.unit`, `test.integration`, `test.frontend`, `test.performance`, `test.regression`, `test.benchmark`, `test.qa-report` |
| Ops & Security | `ops.build`, `ops.health`, `ops.ship`, `ops.guard`, `ops.land-deploy`, `ops.rollback-plan`, `security.scan` |
| Orchestration | `orch.evaluate_quality`, `orch.decide_next`, `orch.check_schedule`, `orch.collect_status`, `orch.record_decision`, `orch.trigger_roles`, `orch.investigate`, `orch.review-readiness` |
| Docs | `docs.release-sync`, `docs.runbook`, `docs.api-changelog` |
| Fixups | `fixups.generate` |
| Simulation | `browse.simulate` |
| Verify | `verify.prd-code`, `verify.design-code`, `verify.coverage-drill`, `verify.security-recheck`, `verify.api-contract`, `verify.accessibility`, `verify.i18n-completeness`, `verify.data-integrity`, `verify.business-logic`, `verify.perf-regression`, `verify.mutation-test`, `verify.load-test`, `verify.sla-compliance`, `verify.e2e-flow` |
| Refactor | `refactor.dead-code`, `refactor.complexity`, `refactor.duplication` |
| Learn | `learn.pattern-extract`, `learn.failure-analysis`, `learn.code-pattern` |
| AI | `ai.model-benchmark` |

## features/ Feature Package Structure
```
features/FEAT-<ID>-<slug>/
├── feature.spec.md          # PRD (required — pipeline blocked without it)
├── feature.tasks.md         # Task breakdown
├── feature.prd.report.json  # PRD health score from normalize
├── context.analysis.json    # Domain context hub (shared across pipeline stages)
├── design.tokens.md         # Design tokens
├── design-ultimate/         # design-tokens-ultimate.json, ultimate-design-report.json, world-class-design-system.css
├── dev.scaffold.md          # Architecture scaffold
├── test.plan.md             # Test plan
├── openapi.json             # Auto-generated OpenAPI spec
├── pipeline-report.json     # Full pipeline execution results
├── .snapshots/              # Stage-by-stage rollback snapshots
├── .github/workflows/       # Feature-specific CI/CD
├── code/
│   ├── backend/             # FastAPI main.py, auth.py, requirements.txt, Dockerfile
│   ├── frontend/            # React/Vue/Angular app
│   ├── database/            # schema.sql or MongoDB schema
│   └── deployment/          # docker-compose.yml, prometheus.yml, alerting_rules.yml
└── tests/                   # pytest test files
```

## docs/ Contracts (Immutable)
```
docs/contracts/
├── execution.contract.md    # Execution path and safety boundaries
├── gate.contract.md         # Quality enforcement rules
├── role.contract.md         # 9 role responsibilities
├── skill.package.spec.md    # Skill package standard
├── decision.contract.md     # Decision format
├── artifact.retention.contract.md  # Artifact retention policy
└── ai-role.enforcement.md   # AI role enforcement rules
```

## Key Relationships
- `pipeline.py` calls skills via `run_skill()` → `skills/<name>/scripts/generate.py` or `run.py`
- `context.analysis.json` is the shared hub: domain, features, endpoints, improvements flow through it
- `gate.py` reads `pipeline-report.json` to enforce quality criteria
- `vision-gate.sh` is the system-level gate (env, secrets, portability, skill structure, contracts)
- `design-loop.py` writes to `design-ultimate/` and `learn/design-knowledge.json`
- `mechanisms.py` provides SmartRollback (snapshots) and BenchmarkSystem used by pipeline
- `vision.py` CLI orchestrates: new-feature → autoplan → auto → gate → ship → canary → retro (gstack Sprint)
- `vision.py` gstack commands: retro, canary, learn(+decay), autoplan, ship, investigate, benchmark, guard, design-consult, multi
