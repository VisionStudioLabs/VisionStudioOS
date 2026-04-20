#!/usr/bin/env bash
# Vision OS Gate — Quality Enforcement
# Runs all gate checks inline (no external shell script dependencies)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SCRIPTS="$ROOT/.vision/scripts"
PASS=0
FAIL=0
WARN=0

ok()   { echo "  [PASS] $1"; PASS=$((PASS+1)); }
fail() { echo "  [FAIL] $1"; FAIL=$((FAIL+1)); }
warn() { echo "  [WARN] $1"; WARN=$((WARN+1)); }

echo "========================================"
echo "VISION OS GATE — QUALITY ENFORCEMENT"
echo "Root: $ROOT"
echo "========================================"

# ── 1. ENV CHECK ─────────────────────────────
echo ""
echo "-- [env] --"
# Detect python command (python3 preferred, fallback to python)
PYCMD=""
if command -v python3 &>/dev/null; then
  PYCMD="python3"
  ok "python3 available"
elif command -v python &>/dev/null; then
  PYCMD="python"
  ok "python available"
else
  fail "python not found"
  PYCMD="python"
fi

if [ -f "$ROOT/requirements.txt" ]; then
  ok "requirements.txt present"
else
  warn "requirements.txt missing"
fi

# ── 2. SECRETS SCAN ──────────────────────────
echo ""
echo "-- [secrets] --"
SECRET_RESULT=$("$PYCMD" -c "
import re, sys
from pathlib import Path
root = Path(r'$ROOT')
patterns = [
    r'AKIA[0-9A-Z]{16}', r'ASIA[0-9A-Z]{16}',
    r'sk-[A-Za-z0-9]{20,}', r'xox[baprs]-',
]
skip = {'.git', 'node_modules', '__pycache__', '.vision/data', '.vision/learn', '.vision/runs'}
exts = {'.py', '.yaml', '.yml', '.json'}
found = []
for f in root.rglob('*'):
    if not f.is_file() or f.suffix not in exts:
        continue
    if any(s in str(f) for s in skip):
        continue
    try:
        text = f.read_text(encoding='utf-8', errors='replace')
        for pat in patterns:
            if re.search(pat, text):
                found.append(str(f.relative_to(root)))
                break
    except Exception:
        pass
for p in found:
    print('SECRET:' + p)
if not found:
    print('OK')
" 2>/dev/null)
FOUND_SECRETS=0
while IFS= read -r line; do
  if [[ "$line" == SECRET:* ]]; then
    fail "Potential secret in: ${line#SECRET:}"
    FOUND_SECRETS=$((FOUND_SECRETS+1))
  fi
done <<< "$SECRET_RESULT"
if [ "$FOUND_SECRETS" -eq 0 ]; then
  ok "No secrets detected"
fi

# ── 3. FORMAT CHECK ──────────────────────────
echo ""
echo "-- [format] --"
PIPELINE="$SCRIPTS/pipeline.py"
if [ -f "$PIPELINE" ]; then
  ok "pipeline.py present"
else
  fail "pipeline.py missing"
fi
if [ -f "$SCRIPTS/gate.py" ]; then
  ok "gate.py present"
else
  fail "gate.py missing"
fi

# ── 4. PORTABILITY CHECK ─────────────────────
echo ""
echo "-- [portability] --"
PORT_RESULT=$("$PYCMD" -c "
from pathlib import Path
root = Path(r'$ROOT')
blocked = ['boto3', 'aws-sdk', 'google-cloud-', 'azure-sdk']
dirs = [root / 'skills', root / '.vision' / 'scripts']
found = []
for d in dirs:
    if not d.exists():
        continue
    for f in d.rglob('*.py'):
        try:
            text = f.read_text(encoding='utf-8', errors='replace')
            for b in blocked:
                if b in text:
                    found.append(str(f.relative_to(root)))
                    break
        except Exception:
            pass
for p in found:
    print('CLOUD:' + p)
if not found:
    print('OK')
" 2>/dev/null)
PORT_FAIL=0
while IFS= read -r line; do
  if [[ "$line" == CLOUD:* ]]; then
    warn "Cloud SDK import in: ${line#CLOUD:}"
    PORT_FAIL=$((PORT_FAIL+1))
  fi
done <<< "$PORT_RESULT"
if [ "$PORT_FAIL" -eq 0 ]; then
  ok "No cloud SDK lock-in detected"
fi

# ── 5. SKILL STRUCTURE CHECK ─────────────────
echo ""
echo "-- [skill-structure] --"
SKILL_FAIL=0
for skill_dir in "$ROOT/skills"/*/; do
  skill_name=$(basename "$skill_dir")
  if [ ! -f "$skill_dir/SKILL.md" ]; then
    fail "SKILL.md missing: $skill_name"
    SKILL_FAIL=$((SKILL_FAIL+1))
  fi
  if [ ! -d "$skill_dir/scripts" ]; then
    fail "scripts/ missing: $skill_name"
    SKILL_FAIL=$((SKILL_FAIL+1))
  fi
  if [ ! -f "$skill_dir/policy.yaml" ]; then
    warn "policy.yaml missing: $skill_name"
  fi
done
if [ "$SKILL_FAIL" -eq 0 ]; then
  ok "All skills have SKILL.md + scripts/"
fi

# ── 6. CONTRACT CHECK ────────────────────────
echo ""
echo "-- [contracts] --"
REQUIRED_CONTRACTS="execution.contract.md gate.contract.md role.contract.md skill.package.spec.md"
CONTRACT_FAIL=0
for c in $REQUIRED_CONTRACTS; do
  if [ ! -f "$ROOT/docs/contracts/$c" ]; then
    fail "Contract missing: $c"
    CONTRACT_FAIL=$((CONTRACT_FAIL+1))
  fi
done
if [ "$CONTRACT_FAIL" -eq 0 ]; then
  ok "All required contracts present"
fi

# ── 7. FEATURE GATE (if VISION_FEATURE_DIR set) ──
echo ""
echo "-- [feature-gate] --"
if [ -n "${VISION_FEATURE_DIR:-}" ] && [ -d "$VISION_FEATURE_DIR" ]; then
  FEAT_DIR="$VISION_FEATURE_DIR"
  if [ -f "$FEAT_DIR/feature.spec.md" ]; then
    ok "feature.spec.md present: $(basename $FEAT_DIR)"
  else
    fail "feature.spec.md missing in $FEAT_DIR"
  fi
  if [ -f "$FEAT_DIR/pipeline-report.json" ]; then
    PIPELINE_SUCCESS=$("$PYCMD" -c "
import json, sys
try:
    d = json.load(open('$FEAT_DIR/pipeline-report.json', encoding='utf-8'))
    print('true' if d.get('pipeline_success') else 'false')
except:
    print('unknown')
" 2>/dev/null)
    if [ "$PIPELINE_SUCCESS" = "true" ]; then
      ok "Pipeline gate: PASS"
    elif [ "$PIPELINE_SUCCESS" = "false" ]; then
      fail "Pipeline gate: FAIL (check pipeline-report.json)"
    else
      warn "Pipeline gate: unknown (pipeline-report.json unreadable)"
    fi
  else
    warn "pipeline-report.json not found — run pipeline first"
  fi
else
  ok "No feature dir specified (set VISION_FEATURE_DIR to check a feature)"
fi

# ── SUMMARY ──────────────────────────────────
echo ""
echo "========================================"
echo "GATE SUMMARY"
echo "========================================"
echo "  PASS: $PASS  WARN: $WARN  FAIL: $FAIL"
echo ""

if [ "$FAIL" -gt 0 ]; then
  echo "STATUS: [BLOCKED] $FAIL check(s) failed — fix before proceeding"
  echo "========================================"
  exit 1
elif [ "$WARN" -gt 0 ]; then
  echo "STATUS: [PASS WITH WARNINGS] $WARN warning(s) — review recommended"
  echo "========================================"
  exit 0
else
  echo "STATUS: [PASS] All checks passed — ready for pipeline"
  echo "========================================"
  exit 0
fi
