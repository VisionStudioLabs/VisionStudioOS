# Decisions Log

- v1.0: Vision Gate introduced as CLI-first quality boundary
- v1.0: LF enforced via `.gitattributes`
- v1.0: MVP defined as Feature Pack Generator
- v3.0: IDE integration via rules-based system ($0 cost)
- v5.2: Code generation added (code.backend/frontend/database/deployment)
- v5.9: 15-stage pipeline finalized, 6 domains validated
- v5.9: Gate criteria unified to 100/100 across all dimensions
- v5.9: Test FEAT domains (ECOM/VIDEO/SCM/SNS/GAME/CITY) deleted after validation
- v5.9: docs/ai-model-strategy.md compressed to actionable strategy (removed analysis-report format)
- v5.9: docs/roles.md updated to reflect 22-skill system (was 14-skill era)
- v5.9: .vision/context/* synced as lean runtime references pointing to docs/ as source of truth
- v6.1: Phase 6.1 planned — first real service development
- v6.1.98: /setup-browser-cookies NOT IMPLEMENTED — IDE 환경에서 불필요.
  Vision OS는 Amazon Q / Cursor / VSCode IDE 안에서 실행됨.
  TestClient + 코드 기반 인증 토큰 생성으로 충분.
  실제 브라우저 쿠키 임포트는 headless browser 독립 실행 환경에서만 필요.
  향후 Vision OS가 독립 SaaS로 운영될 때 재검토.
- v6.1.98: /pair-agent NOT IMPLEMENTED — 단일 AI 파이프라인으로 충분.
  Vision OS는 단일 AI(Amazon Q)가 21단계 파이프라인 전체를 실행.
  멀티 에이전트 협업은 여러 AI가 동시에 같은 브라우저를 공유해야 할 때 필요.
  현재 아키텍처에서 불필요. 향후 멀티 에이전트 오케스트레이션 도입 시 재검토.
- v6.1.98: /codex NOT IMPLEMENTED — dev.code-review adversarial 8개 pass가 더 나은 대안.
  gstack /codex: 외부 OpenAI API 호출 필요, 비용 발생, 네트워크 의존성.
  Vision OS: Pass1(Static 9개) + Pass2(Adversarial 8개) = 17개 체크, $0, 즉시 실행.
  교차 분석(overlap=고신뢰, unique_adversarial=다른 관점)으로 동일한 목적 달성.
  향후 실제 멀티 AI 환경(Claude + GPT + Gemini)에서 ai.model-benchmark로 확장 예정.
- v6.1: File system optimization — vision-gate.sh rewritten (removed 10 broken external script deps), pipeline.bat/sh fixed (pipeline-enhanced.py → pipeline.py), 13 missing policy.yaml files added to skills, .env.example created (.env standardized), .gitignore updated
- v6.1: .ai-rules.md and .amazonq/rules/ai-rules.md synchronized (CRLF→LF, path inconsistencies fixed: docs/project.roadmap.md → docs/roadmap.md, docs/architecture.master.md → docs/architecture.md)
- v6.1: .gitignore updated — removed *.vsix blanket exclusion (keep distribution vsix), added .vision/approvals/ to ignored paths
- v6.1: .env clarified as local-only (not template), .env.example updated with clearer instructions
- v6.1: .vision/context/architecture.md updated to reflect v5.9 15-stage pipeline and current script inventory
- v6.1: pipeline.py BOM removed + CRLF→LF (153684→150631 bytes), .vision/bin/vision simplified to vision.py wrapper (16070→326 bytes)
- v6.1: dev.checklist/scripts/generate.py fixed — outputs now go to feature_dir/ not skills/dev.checklist/outputs/
- v6.1: design.curation/tests/test_curation.py + design.validator/tests/test_validator.py created (empty test dirs filled)
- v6.1: Memory Bank completed — structure.md, tech.md, guidelines.md created in .amazonq/rules/memory-bank/
- v6.1: vision.config.yaml BOM removed + CRLF→LF; .vision/core/*.py CRLF→LF (gate_system, role_coordinator, async_processor, intelligent_cache, memory_pool); .vision/context/boundaries.md CRLF→LF
- v6.1: memory_pool.py fixed — missing 'import queue' added (was NameError at runtime)
- v6.1: context-analyzer.py _detect_domain() synchronized with pipeline.py detect_feature_type() — now covers same 8 domains (gaming/social_media/supply_chain/video_streaming/ecommerce/iot/payment/smart_city) with same scoring weights
- v6.1: orch.check_schedule/collect_status/decide_next/evaluate_quality generate.py fixed — outputs now go to feature_dir/ not skills/*/outputs/; stale outputs/ files deleted
- v6.1: Empty outputs/ directories removed from design.map, design.tokens, dev.scaffold, fixups.generate, prd.normalize, tasks.generate, test.plan
- v6.1: Session 3 deep analysis — skills/code.backend/generate.py + skills/code.database/generate.py BOM+CRLF removed (fix_enc.py script)
- v6.1: gate.py check_prd_quality() upgraded — now reads feature.prd.report.json (normalize.py output, 16-section scoring) instead of obsolete 3-section check; CORE-MISSING warnings become gate failures
- v6.1: benchmark.py replaced with thin wrapper delegating to design-loop.WorldClassBenchmarkEngine (duplicate class eliminated)
- v6.1: analyzers/prd-analyzer.py replaced with normalize.py delegation wrapper (duplicate PRD scoring eliminated)
- v6.1: analyzers/security-analyzer.py rewritten — uses sys.executable for bandit/pip-audit, static pattern fallback for secrets, no trufflehog dependency
- v6.1: analyzers/code-analyzer.py rewritten — uses sys.executable for pylint/mypy/bandit, removed radon/coverage duplication with pipeline._code_quality_loop
- v6.1: analyzers/design-analyzer.py rewritten — static analysis of design tokens/CSS, no axe/lighthouse dependency
- v6.1: autofix.py tool checks converted to sys.executable -m pattern (Windows-safe), bare except replaced with except Exception
- v6.1: test-local.py requests import wrapped in try/except (ImportError protection)
- v6.1: All 63 Python files verified: 0 syntax errors, 0 BOM/CRLF issues, 0 cloud SDK lock-in, 0 secrets
- v6.1: verify_gate.py (temp) ran 9/9 checks PASS — deleted after verification
- v6.1.3: Full file system deep optimization (Session 5) — 6 bugs fixed across 5 files:
  - pipeline.py: domain_map 'payment':'fintech' → 'payment':'payment' (8-domain alignment)
  - pipeline.py: improve_code_intelligent() python→sys.executable (Windows-safe)
  - pipeline.py: measure_coverage() python→sys.executable (Windows-safe)
  - pipeline.py: add_tests_intelligent() write_text encoding='utf-8' added
  - autofix.py: auth.py template TODO removed, os.getenv JWT_SECRET_KEY added (real structure)
  - unified-orchestrator-v2.py: _analyze_prd_quality() read_text encoding='utf-8' added
  - plugin_system.py: check_tool_available() python -m fallback added (Windows-safe)
  - relevance-scorer.py: context.analysis.json write→merge (pipeline keys preserved)
  - vision-gate.sh: python3 hardcoding → PYCMD variable (python3/python auto-detect)
- v6.1.4: Full file system deep optimization (Session 6) — 30+ encoding/domain bugs fixed across 6 skill files:
  - code.backend/generate.py: fintech→payment domain routing fix, dead code (ai_ml/fintech routes) removed, 15+ write_text encoding='utf-8' added (Dockerfile x4, ml_requirements, fintech_requirements, generic template/requirements)
  - code.database/generate.py: _generate_video_streaming_schema() write_text encoding added
  - code.frontend/generate.py: 8 write_text/read_text encoding fixes (App.jsx, App.css, package.json x3, template reads)
  - code.deployment/generate.py: 3 encoding fixes (docker-compose.yml, ci-cd.yml, template reads)
  - dev.scaffold/generate.py: 5 encoding fixes (main.py, requirements.txt, Dockerfile, schema.sql, docker-compose.yml, test_api.py, pytest.ini)
  - fixups.generate/generate.py: sys.argv[1] support added (was ignoring pipeline feature_dir arg)
- v6.1.13: Full Filesystem Deep Optimization (Session 7) -- 9 issues fixed across 9 files:
  - orch.record_decision/generate.py: outputs/ dir -> feature_dir (Zero-to-One violation fixed)
  - orch.trigger_roles/generate.py: outputs/ dir -> feature_dir + emoji -> ASCII ([APPROVAL REQUIRED])
  - orch.collect_status/generate.py: json.dumps ensure_ascii=False added
  - designer.yaml: skill.design.tokens.stub/map.stub -> skill.design.tokens/map (stub suffix bug)
  - vision.py cmd_status: emoji -> ASCII (OK/MISSING/PASS/FAIL/ERR)
  - pipeline.py generate_final_report: json.dumps ensure_ascii=False added
  - prd.generate detect_domain(): expanded 2->8 domains (aligned with pipeline.py detect_feature_type)
  - execution/policy.yaml + backends.yaml: CRLF->LF
  - planner/developer/tester/pipeline.pdd.yaml + fixups.generate.yaml + runbooks/dev.md: CRLF->LF
  - All 59 Python files: 0 syntax errors
