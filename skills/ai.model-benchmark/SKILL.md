# ai.model-benchmark

**Purpose:** Cross-model benchmark — compare AI model performance for Vision OS tasks.
gstack gstack-model-benchmark equivalent.

**What it does:**
- Runs the same prompt through available AI models
- Measures: latency, quality score, token efficiency
- Saves baseline to knowledge.json
- Recommends best model per task type (design/code/test/security)
- Tracks model performance trends over time

**Inputs:** feature_dir (context), task_type (design/code/test/security/general)
**Outputs:** model-benchmark-report.json

**Gate Criteria:** gate_pass=True always (benchmark never blocks)

**Model routing strategy:**
- Design tasks → model with best visual/creative score
- Code tasks → model with best code quality score
- Security tasks → model with best security analysis score
- General → model with best overall score

**Used by:** AI Orchestrator Role, pipeline [LEARN] stage
