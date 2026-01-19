#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# Vision Studio OS - Quality Selftest
#
# Validates:
# 1) baseline green => PASS
# 2) yellow => FAIL when 0/x, PASS when 1/x
# 3) red   => FAIL when 0/x, PASS when 1/x
# 4) shipped => FAIL unless prd=green (and shipped evidence file is present/checked if gate enforces it)
#
# Safety: backs up & restores feature.spec.md and shipped.md
#
# Usage:
#   FEATURE_DIR=features/FEAT-0001-xxx .vision/scripts/quality-selftest.sh
# =============================================================================

FEATURE_DIR="${FEATURE_DIR:-${1:-}}"
if [[ -z "$FEATURE_DIR" ]]; then
  echo "❌ FEATURE_DIR not set. Example:"
  echo "   FEATURE_DIR=features/FEAT-0001-feature-pack-generator .vision/scripts/quality-selftest.sh"
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
ABS_FEATURE="$ROOT/$FEATURE_DIR"

SPEC="$ABS_FEATURE/feature.spec.md"
FIXUPS="$ABS_FEATURE/feature.fixups.md"
SHIPPED="$ABS_FEATURE/shipped.md"
VISION="$ROOT/.vision/bin/vision"

log(){ echo "==> $*"; }
die(){ echo "❌ $*" 1>&2; exit 2; }

[[ -d "$ABS_FEATURE" ]] || die "Feature dir not found: $ABS_FEATURE"
[[ -f "$SPEC" ]] || die "Missing: $SPEC"
[[ -x "$VISION" ]] || die "Missing executable: $VISION"

STAMP="$(date +%Y%m%d-%H%M%S 2>/dev/null || true)"
if [[ -z "${STAMP:-}" ]]; then
  STAMP="$(python - <<'PY'
import datetime; print(datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
PY
)"
fi

SPEC_BAK="$SPEC.bak.$STAMP"
SHIPPED_BAK="$SHIPPED.bak.$STAMP"

log "Quality Selftest: feature=$FEATURE_DIR"
log "Backup spec -> $SPEC_BAK"
cp "$SPEC" "$SPEC_BAK"

if [[ -f "$SHIPPED" ]]; then
  log "Backup shipped -> $SHIPPED_BAK"
  cp "$SHIPPED" "$SHIPPED_BAK"
else
  log "Backup shipped -> (none)"
fi

restore_all () {
  set +e
  log "Restore spec from backup"
  cp "$SPEC_BAK" "$SPEC"
  if [[ -f "$SHIPPED_BAK" ]]; then
    log "Restore shipped from backup"
    cp "$SHIPPED_BAK" "$SHIPPED"
  else
    if [[ -f "$SHIPPED" ]]; then
      log "Remove shipped.md created by selftest"
      rm -f "$SHIPPED"
    fi
  fi
  log "Done (restored)"
}
trap restore_all EXIT

run_prd_normalize () { "$VISION" run-skill skill.prd.normalize "$FEATURE_DIR" >/dev/null; }
gen_fixups_once    () { "$VISION" gen-fixups "$FEATURE_DIR" >/dev/null; }

gate_rc () {
  set +e
  VISION_FEATURE_DIR="$FEATURE_DIR" "$VISION" gate >/dev/null
  rc=$?
  set -e
  echo "$rc"
}

make_prd_yellow () {
  SPEC="$SPEC" python - <<'PY'
import os,re
p=os.environ["SPEC"]
s=open(p,'r',encoding='utf-8').read()
# clear a few known fields (warnings -> yellow)
repls = [
  (r'(\bowner:\s*)([^\n#]+)', r'\1'),
  (r'(\bproblem:\s*)([^\n#]+)', r'\1'),
  (r'(\bwhy_now:\s*)([^\n#]+)', r'\1'),
  (r'(\bprimary_user:\s*)([^\n#]+)', r'\1'),
  (r'(\bprimary_journey:\s*)([^\n#]+)', r'\1'),
  (r'(\bsecurity:\s*)([^\n#]+)', r'\1'),
  (r'(\bperformance:\s*)([^\n#]+)', r'\1'),
  (r'(\bportability:\s*)([^\n#]+)', r'\1'),
]
for pat, rep in repls:
  s = re.sub(pat, rep, s)
open(p,'w',encoding='utf-8').write(s)
print("made_yellow: True")
PY
}

make_prd_red () {
  SPEC="$SPEC" python - <<'PY'
import os,re
p=os.environ["SPEC"]
lines=open(p,'r',encoding='utf-8').read().splitlines(True)
out=[]
removed=False
for line in lines:
  if (not removed) and re.match(r'^\s*##\s+Non-Functional Requirements\s*$', line):
    removed=True
    continue
  out.append(line)
open(p,'w',encoding='utf-8').write(''.join(out))
print("removed_header:", removed)
PY
}

set_status () {
  local new="$1"
  SPEC="$SPEC" NEW_STATUS="$new" python - <<'PY'
import os,re
p=os.environ["SPEC"]
new=os.environ["NEW_STATUS"]
lines=open(p,'r',encoding='utf-8').read().splitlines(True)

done=False
for i,line in enumerate(lines):
  m=re.match(r'^(\s*-\s*status:\s*)([^#\n]+)(.*)$', line)
  if m and not done:
    lines[i]=m.group(1)+new+m.group(3)
    done=True
    break

if not done:
  out=[]
  inserted=False
  for line in lines:
    out.append(line)
    if (not inserted) and re.match(r'^\s*##\s+Feature Meta\s*$', line):
      out.append(f"- status: {new}\n")
      inserted=True
  lines=out

open(p,'w',encoding='utf-8').writelines(lines)
print("set_status:", new)
PY
}

check_one_fixup () {
  FIXUPS="$FIXUPS" python - <<'PY'
import os
p=os.environ["FIXUPS"]
lines=open(p,'r',encoding='utf-8').read().splitlines(True)
for i,line in enumerate(lines):
  if line.startswith("- [ ] "):
    lines[i]=line.replace("- [ ] ","- [x] ",1)
    break
open(p,'w',encoding='utf-8').writelines(lines)
print("checked_one_fixup: True")
PY
}

write_shipped_md_good () {
  mkdir -p "$(dirname "$SHIPPED")"
  cat > "$SHIPPED" <<EOF
# Shipped Evidence - Selftest

## Metadata
- Ship Date: 2026-01-19
- Owner: selftest
- PR/Commit Link: https://example.com/pr/123

## Required Checklist (must be checked for shipped)
- [x] Run PRD normalize (report generated)
- [x] Confirm PRD health is green
- [x] Vision Gate PASS (recorded)
- [x] Link PR/Commit (above)

## Gate Evidence
- gate command: \`VISION_FEATURE_DIR=$FEATURE_DIR .vision/bin/vision gate\`
- result: PASS / exit=0
EOF
}

# -----------------------------------------------------------------------------
# TEST 1) baseline green PASS
# -----------------------------------------------------------------------------
log "=============================="
log "TEST 1) Baseline (green => PASS)"
log "=============================="
run_prd_normalize
gen_fixups_once
rc="$(gate_rc)"
echo "gate rc=$rc"
[[ "$rc" -eq 0 ]] || die "Baseline should PASS but failed (rc=$rc)"

# -----------------------------------------------------------------------------
# TEST 2) yellow enforcement
# -----------------------------------------------------------------------------
log "=============================="
log "TEST 2) YELLOW enforcement"
log "=============================="
make_prd_yellow
run_prd_normalize
gen_fixups_once
rc="$(gate_rc)"
echo "gate rc(yellow,0/x)=$rc"
[[ "$rc" -ne 0 ]] || die "Expected FAIL for yellow with 0/x but got PASS"

check_one_fixup
rc="$(gate_rc)"
echo "gate rc(yellow,1/x)=$rc"
[[ "$rc" -eq 0 ]] || die "Expected PASS for yellow after 1 fixup checked"

# -----------------------------------------------------------------------------
# TEST 3) red enforcement
# -----------------------------------------------------------------------------
log "=============================="
log "TEST 3) RED enforcement"
log "=============================="
cp "$SPEC_BAK" "$SPEC"
make_prd_red
run_prd_normalize
gen_fixups_once
rc="$(gate_rc)"
echo "gate rc(red,0/x)=$rc"
[[ "$rc" -ne 0 ]] || die "Expected FAIL for red with 0/x but got PASS"

check_one_fixup
rc="$(gate_rc)"
echo "gate rc(red,1/x)=$rc"
[[ "$rc" -eq 0 ]] || die "Expected PASS for red after 1 fixup checked"

# -----------------------------------------------------------------------------
# TEST 4) shipped rule
# -----------------------------------------------------------------------------
log "=============================="
log "TEST 4) shipped rule"
log "=============================="
cp "$SPEC_BAK" "$SPEC"
make_prd_yellow
run_prd_normalize
NEW_STATUS="shipped" NEW_STATUS="$NEW_STATUS" set_status "shipped" >/dev/null 2>&1 || true
rc="$(gate_rc)"
echo "gate rc(shipped+yellow)=$rc"
[[ "$rc" -ne 0 ]] || die "Expected FAIL for shipped when PRD is not green"

cp "$SPEC_BAK" "$SPEC"
run_prd_normalize
gen_fixups_once
write_shipped_md_good
NEW_STATUS="shipped" NEW_STATUS="$NEW_STATUS" set_status "shipped" >/dev/null 2>&1 || true
rc="$(gate_rc)"
echo "gate rc(shipped+green)=$rc"
[[ "$rc" -eq 0 ]] || die "Expected PASS for shipped when PRD is green"

log "✅ Quality Selftest: ALL PASS"
