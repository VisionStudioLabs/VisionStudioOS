# Vision OS — Development Guidelines

## 1. Zero-to-One Rules (Absolute)

### No Temporary Files
Never create: `ANALYSIS-*.md`, `REPORT-*.md`, `CLEANUP-*.md`, `GUIDE-*.md`, `TEMP-*.md`, `demo-*.*`, `test-*.*`, `*.bak`, `*.backup`

Instead: update `docs/roadmap.md` (progress), `docs/architecture.md` (system changes), existing feature files.

### Update First, Create Last
Before creating any file, ask: Can I update an existing file? (99% of the time: YES)

Standard update targets:
- Progress → `docs/roadmap.md`
- Architecture → `docs/architecture.md`
- Design → `docs/design-system.md`
- Features → `features/FEAT-*/feature.spec.md`
- Errors → `docs/error-codes.md`

### Gate Is Law
Gate failure = stop work. Gate bypass = absolutely forbidden. No "fix it later."

### PRD Is Truth
PRD GREEN (80+) required before pipeline. No code without PRD. No assumptions.

---

## 2. Python Code Patterns

### File Header
```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module docstring — purpose and usage.
"""
```

### Encoding — Always Explicit
```python
# Reading files
content = path.read_text(encoding='utf-8', errors='replace')

# Writing files
path.write_text(content, encoding='utf-8')

# subprocess with text output
result = subprocess.run(cmd, capture_output=True, text=True,
                        encoding='utf-8', errors='replace', timeout=120)
```
**Never** use `open()` without `encoding='utf-8'`. **Never** use `errors='ignore'` for write operations.

### subprocess — Security Pattern
```python
import shlex

# CORRECT: list form (no shell injection)
result = subprocess.run([sys.executable, str(script), str(arg)],
                        capture_output=True, text=True,
                        encoding='utf-8', errors='replace', timeout=120)

# WRONG: shell=True
result = subprocess.run(f"python {script}", shell=True, ...)  # NEVER
```

### sys.executable — Always Use It
```python
# CORRECT: uses the same Python interpreter
subprocess.run([sys.executable, '-m', 'pylint', str(file)], ...)
subprocess.run([sys.executable, str(skill_path), str(feature_dir)], ...)

# WRONG: hardcoded python/python3
subprocess.run(['python', script], ...)  # NEVER
```

### Path Handling — Always Absolute
```python
# CORRECT: absolute paths relative to script location
ROOT = Path(__file__).parent.parent.parent  # from .vision/scripts/
SKILLS_DIR = ROOT / 'skills'
VISION_DIR = ROOT / '.vision'

# WRONG: relative/hardcoded paths
Path('.vision')          # NEVER — depends on cwd
Path('skills/prd.normalize')  # NEVER
```

### JSON I/O Pattern
```python
# Read with error handling
try:
    data = json.loads(path.read_text(encoding='utf-8', errors='replace'))
except Exception:
    data = {}

# Write with ensure_ascii=False for Korean/Unicode
path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding='utf-8')
```

### main() Pattern
```python
def main():
    if len(sys.argv) != 2:
        print("Usage: python script.py <feature_dir>")
        sys.exit(1)
    feature_dir = Path(sys.argv[1])
    if not feature_dir.exists():
        print(f"Error: {feature_dir} does not exist")
        sys.exit(1)
    # ... logic ...
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
```

### Skill Script Pattern
All skill scripts accept `feature_dir` as `sys.argv[1]` and fall back to `Path.cwd()`:
```python
def main():
    feature_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    # ... generate artifacts in feature_dir ...
    print(f"Generated: {output_file}")

if __name__ == "__main__":
    main()
```

---

## 3. Skill Development Standards

### Skill Package Structure (Required)
```
skills/<category.name>/
├── SKILL.md          # Purpose, usage, inputs, outputs, gate criteria
├── policy.yaml       # risk_level, requires_approval, timeout, network_access
├── scripts/
│   └── generate.py   # or run.py — main execution script
└── tests/
    └── test_basic.ps1  # or test_generate.ps1 / test_basic.sh
```

### policy.yaml Pattern
```yaml
skill:
  name: category.name
  version: "1.0"
  risk_level: low  # low | medium | high
  requires_approval: false
  timeout: 120
  network_access: false
  outputs:
    - filename.json
    - filename.md
```

### Skill Output Pattern
Skills write JSON reports for gate consumption:
```python
report = {
    "gate_pass": gate_pass,   # bool — required
    "score": score,           # int 0-100 — required
    "timestamp": datetime.now().isoformat(),
    # domain-specific fields...
}
(feature_dir / 'skill-name-report.json').write_text(
    json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8'
)
print(f"  [GATE] {'PASS' if gate_pass else 'FAIL'}")
sys.exit(0 if gate_pass else 1)
```

---

## 4. Domain Detection Pattern

Domain detection is used consistently across `pipeline.py`, `context-analyzer.py`, and `design-loop.py`. Always follow this priority order:

```python
def detect_domain(feature_dir: Path, prd_content: str) -> str:
    # 1. Directory name takes highest priority
    dir_name = feature_dir.name.lower()
    if 'smart-city' in dir_name or 'city' in dir_name: return 'smart_city'
    if 'gaming' in dir_name or 'game' in dir_name:     return 'gaming'
    if 'social' in dir_name or 'sns' in dir_name:      return 'social_media'
    if 'supply' in dir_name or 'scm' in dir_name:      return 'supply_chain'
    if 'video' in dir_name or 'stream' in dir_name:    return 'video_streaming'
    if 'ecom' in dir_name or 'shop' in dir_name:       return 'ecommerce'
    if 'iot' in dir_name:                              return 'iot'
    if 'payment' in dir_name or 'fin' in dir_name:     return 'payment'

    # 2. Keyword scoring (high-weight unique keywords score 3, generic score 1)
    # ... scoring logic ...
    return best if best_score > 0 else 'general'
```

Supported domains: `smart_city`, `gaming`, `social_media`, `supply_chain`, `video_streaming`, `ecommerce`, `iot`, `payment`, `general`

---

## 5. context.analysis.json — Shared Hub Pattern

`context.analysis.json` is the inter-stage communication hub. Stages read and write to it:

```python
ctx_file = feature_dir / 'context.analysis.json'
ctx = {}
if ctx_file.exists():
    try:
        ctx = json.loads(ctx_file.read_text(encoding='utf-8', errors='replace'))
    except Exception:
        pass

# Add data
ctx['domain'] = detected_domain
ctx['features'] = features_list

# Save
ctx_file.write_text(json.dumps(ctx, indent=2, ensure_ascii=False), encoding='utf-8')
```

Key fields written by pipeline stages:
- `domain` — detected domain (stage 5b, 6)
- `modules` — extracted modules (stage 2)
- `features` — atomic features (stage 3)
- `required_endpoints` — endpoint mapping (stage 3)
- `tasks_generated` — bool (stage 4)
- `known_issues` — from history (stage 6)
- `previous_improvements` — from learning (stage 6, 15)

---

## 6. Docker Compose — No version: Key
```yaml
# CORRECT (Compose v2+)
services:
  backend:
    build: ../backend
    ports:
      - "8000:8000"

# WRONG (deprecated)
version: '3.8'   # NEVER add this
services:
  ...
```

---

## 7. Gate Report Pattern

Pipeline stages report scores for gate consumption via `pipeline-report.json`:

```python
report_data = {
    'results': results,           # all stage results
    'elapsed': elapsed,
    'timestamp': datetime.now().isoformat(),
    'pipeline_success': pipeline_success,  # bool — gate reads this
    'verified': stage13_verified,          # bool
    'coverage': coverage_pct,             # int
    'scores': {
        'prd': prd_score,
        'test': test_score,
        'security': sec_score,
        'performance': perf_score,
        'deployment': verified_bool,
        'design': design_score,
        'coverage': coverage_pct,
        'response_ms': response_ms,  # float or 'not_measured'
    },
    'stage_timings': stage_timings,  # dict[stage_name, seconds]
}
```

Gate criteria (`_compute_success`):
```python
base_ok = prd_score >= 100 and unit_ok and sec_score >= 100
ops_ok  = db_score >= 100 and mon_score >= 100 and perf_score >= 90
cov_ok  = coverage >= 95
return base_ok and ops_ok and cov_ok
```

---

## 8. Learning History Pattern

Pipeline stores execution history in `.vision/learn/knowledge.json`:

```python
history = {
    'executions': [
        {
            'timestamp': '...',
            'feature': 'FEAT-001-...',
            'feature_type': 'gaming',
            'scores': {...},
            'failed_tests': ['tests/test_api.py::test_health'],
            'success': True,
        }
    ],
    'patterns': {
        'gaming': {
            'modules': ['game_session', 'matchmaking'],
            'known_issues': ['tests/test_api.py::test_session_join'],
            'required_deps': ['fastapi', 'redis', 'python-multipart'],
            'code_standards': ['use datetime.now(timezone.utc)'],
        }
    },
    'improvements': [
        {'timestamp': '...', 'feature_type': 'gaming', 'improvement': '...'}
    ]
}
```

---

## 9. TypeScript (VSCode Extension) Patterns

### Activation Events
Extension activates on: `workspaceContains:**/.vision`, vision commands, `onLanguage:markdown`

### Command Registration Pattern
```typescript
context.subscriptions.push(
    vscode.commands.registerCommand('vision.gate', async () => {
        // use VisionRunner to execute .vision/scripts/gate.py
    })
);
```

### LSP Client Pattern
```typescript
// lspClient.ts — document selector targets feature.spec.md only
const clientOptions: LanguageClientOptions = {
    documentSelector: [{ scheme: 'file', pattern: '**/feature.spec.md' }],
    synchronize: {
        fileEvents: workspace.createFileSystemWatcher('**/feature.spec.md')
    }
};
```

---

## 10. File Naming Conventions
- All lowercase with dashes: `lowercase-with-dashes.md`
- Features: `FEAT-{ID}-{slug}` (e.g., `FEAT-0001-payment-system`)
- Skills: `category.name` (e.g., `prd.normalize`, `code.backend`)
- Contracts: `{topic}.contract.md`
- No spaces, no special characters (only letters, numbers, dashes, dots, underscores)

## 11. Anti-Patterns (Never Do)
- ❌ `Path('.vision')` — use `Path(__file__).parent... / '.vision'`
- ❌ `subprocess.run(cmd, shell=True)` — use list form
- ❌ `['python', script]` — use `[sys.executable, script]`
- ❌ `open(file)` without `encoding='utf-8'`
- ❌ `version: '3.8'` in docker-compose.yml
- ❌ Emoji in print() statements — use ASCII `[OK]`, `[FAIL]`, `[WARN]`
- ❌ Hardcoded cloud SDK imports (`boto3`, `aws-sdk`, etc.)
- ❌ Gate bypass or "fix it later"
- ❌ Running pipeline with RED PRD health
- ❌ Creating files outside standard structure
- ❌ Writing skill outputs to `skills/*/outputs/` — always write to `feature_dir/`
- ❌ `json.dumps(data)` without `ensure_ascii=False` when content may contain Korean/Unicode
- ❌ Skill role yaml with `.stub` suffix — use exact skill names (e.g. `skill.design.tokens` not `skill.design.tokens.stub`)
- ❌ CRLF line endings in yaml/md files — use LF only
