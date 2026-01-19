#!/usr/bin/env bash
set -euo pipefail

# =============================================================================
# Vision Studio OS - Shipped Check (A-Policy add-on)
#
# Purpose:
# - Enforce "release discipline" when a feature is marked as shipped.
#
# Inputs (per feature_dir):
# - feature.spec.md          (reads Feature Meta: - status: shipped|active...)
# - feature.prd.report.json  (must exist; prd.health.level must be green)
# - shipped.md               (feature evidence file; must exist and have required checks)
#
# Rules:
# - If status != shipped: PASS (no-op)
# - If status == shipped:
#   1) PRD report MUST exist
#   2) prd.health.level MUST be green
#   3) <feature_dir>/shipped.md MUST exist
#   4) shipped.md MUST have REQUIRED checklist items checked (marked - [x]) AND
#      MUST include Evidence fields (Ship date / Owner / PR link)
#
# Exit codes:
# - 0: PASS
# - 1: Policy enforcement FAIL (block gate)
# - 2: Script/system error (misconfig, missing feature dir, etc.)
# =============================================================================

die ()  { echo "❌ $*" 1>&2; exit 2; }
fail () { echo "❌ $*" 1>&2; exit 1; }
warn () { echo "⚠️  $*" 1>&2; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
feature_dir="${VISION_FEATURE_DIR:-}"

echo "Shipped Check: start"

if [[ -z "$feature_dir" ]]; then
  warn "VISION_FEATURE_DIR not set -> skipping shipped-check"
  echo "Shipped Check: done"
  exit 0
fi

abs_feature="$ROOT/$feature_dir"
[[ -d "$abs_feature" ]] || die "Feature dir not found: $abs_feature"

spec="$abs_feature/feature.spec.md"
report="$abs_feature/feature.prd.report.json"
shipped_file="$abs_feature/shipped.md"

echo "Shipped Check: feature=$feature_dir"
echo "Shipped Check: shipped.md=$feature_dir/shipped.md"

# --- Read status from spec (best-effort, portable) ----------------------------
status="unknown"
if [[ -f "$spec" ]]; then
  raw_status="$(sed -nE 's/^[[:space:]]*-[[:space:]]*status:[[:space:]]*([^#]+).*$/\1/p' "$spec" | head -n 1 || true)"
  raw_status="${raw_status:-}"
  status="$(echo "$raw_status" | awk '{print $1}' | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z]+//g')"
  status="${status:-unknown}"
fi

echo "Shipped Check:"
echo "- spec.status: $status"

# If not shipped -> no-op
if [[ "$status" != "shipped" ]]; then
  echo "OK: shipped-check -> not shipped (no enforcement)"
  echo "Shipped Check: done"
  exit 0
fi

# --- For shipped: enforce PRD report exists + green ---------------------------
[[ -f "$report" ]] || fail "status=shipped but PRD report missing. Run: vision run-skill skill.prd.normalize $feature_dir"

level="$(sed -nE 's/.*"level"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' "$report" | head -n 1 || true)"
score="$(sed -nE 's/.*"score"[[:space:]]*:[[:space:]]*([0-9]+).*/\1/p' "$report" | head -n 1 || true)"
level="${level:-unknown}"
score="${score:-unknown}"
level="$(echo "$level" | tr '[:upper:]' '[:lower:]')"

echo "- prd.health.level: $level"
echo "- prd.health.score: $score"

[[ "$level" == "green" ]] || fail "status=shipped requires prd.health.level=green (got $level)"

# --- shipped.md evidence file must exist --------------------------------------
[[ -f "$shipped_file" ]] || fail "status=shipped requires $feature_dir/shipped.md (evidence file) to exist"

# --- Required checklist items -------------------------------------------------
# We enforce presence of these exact markers in shipped.md:
# - [x] PRD normalize ran (report exists)
# - [x] PRD level green confirmed
# - [x] Gate PASS recorded
# - [x] Release evidence added (PR link)
#
# Note: We intentionally check specific lines using awk for portability.
required_count=0
checked_count=0

# Count required items present (by label keyword)
required_count="$(awk '
  BEGIN{c=0}
  /\- \[[xX]\] Run PRD normalize/ {c++}
  /\- \[[xX]\] Confirm PRD health is green/ {c++}
  /\- \[[xX]\] Vision Gate PASS/ {c++}
  /\- \[[xX]\] Link PR\/Commit/ {c++}
  END{print c+0}
' "$shipped_file")"

# Must meet all 4
if [[ "$required_count" -lt 4 ]]; then
  echo "Shipped Check: shipped.md missing required checked items."
  echo "Required checked items:"
  echo "- [x] Run PRD normalize"
  echo "- [x] Confirm PRD health is green"
  echo "- [x] Vision Gate PASS"
  echo "- [x] Link PR/Commit"
  fail "shipped.md requirements not satisfied (checked_required=$required_count/4)"
fi

# --- Required evidence fields -------------------------------------------------
# Enforce these fields are filled (not left as TODO/empty):
# Ship Date, Owner, PR/Commit Link
missing_fields=0

# Ship Date
if ! awk 'BEGIN{ok=0}
  /^- Ship Date:[[:space:]]*/{
    v=$0
    sub(/^- Ship Date:[[:space:]]*/, "", v)
    if(v != "" && v !~ /TODO|TBD|__+/) ok=1
  }
  END{exit(ok?0:1)}
' "$shipped_file"; then
  echo "Shipped Check: missing Ship Date in shipped.md"
  missing_fields=$((missing_fields+1))
fi

# Owner
if ! awk 'BEGIN{ok=0}
  /^- Owner:[[:space:]]*/{
    v=$0
    sub(/^- Owner:[[:space:]]*/, "", v)
    if(v != "" && v !~ /TODO|TBD|__+/) ok=1
  }
  END{exit(ok?0:1)}
' "$shipped_file"; then
  echo "Shipped Check: missing Owner in shipped.md"
  missing_fields=$((missing_fields+1))
fi

# PR/Commit Link
if ! awk 'BEGIN{ok=0}
  /^- PR\/Commit Link:[[:space:]]*/{
    v=$0
    sub(/^- PR\/Commit Link:[[:space:]]*/, "", v)
    if(v != "" && v !~ /TODO|TBD|__+/) ok=1
  }
  END{exit(ok?0:1)}
' "$shipped_file"; then
  echo "Shipped Check: missing PR/Commit Link in shipped.md"
  missing_fields=$((missing_fields+1))
fi

if [[ "$missing_fields" -gt 0 ]]; then
  fail "shipped.md evidence fields incomplete (missing_fields=$missing_fields)"
fi

echo "OK: shipped-check -> shipped discipline verified"
echo "Shipped Check: done"
exit 0

