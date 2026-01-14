#!/usr/bin/env bash
set -euo pipefail

die () { echo "❌ $*" 1>&2; exit 2; }
warn () { echo "⚠️  $*" 1>&2; }

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
feature_dir="${VISION_FEATURE_DIR:-}"

echo "Fixups Check: start"

if [[ -z "$feature_dir" ]]; then
  warn "VISION_FEATURE_DIR not set -> skipping fixups-check (example: VISION_FEATURE_DIR=features/FEAT-0001-...)"
  exit 0
fi

abs_feature="$ROOT/$feature_dir"
[[ -d "$abs_feature" ]] || die "Feature dir not found: $abs_feature"

report="$abs_feature/feature.prd.report.json"
fixups="$abs_feature/feature.fixups.md"

echo "Fixups Check: feature=$feature_dir"
echo "Fixups Check: report=$feature_dir/feature.prd.report.json"
echo "Fixups Check: fixups=$feature_dir/feature.fixups.md"

if [[ ! -f "$report" ]]; then
  warn "PRD report missing -> skipping enforcement"
  exit 0
fi

# Parse JSON with sed only (no grep/head pipes that can be weird on some environments)
level="$(sed -nE 's/.*"level"[[:space:]]*:[[:space:]]*"([^"]+)".*/\1/p' "$report" | head -n 1 || true)"
score="$(sed -nE 's/.*"score"[[:space:]]*:[[:space:]]*([0-9]+).*/\1/p' "$report" | head -n 1 || true)"

level="${level:-unknown}"
score="${score:-unknown}"

# Count checkboxes using awk (fast, no pipefail surprises)
total=0
done_count=0
if [[ -f "$fixups" ]]; then
  total="$(awk '/^- \[[ xX]\] /{c++} END{print c+0}' "$fixups")"
  done_count="$(awk '/^- \[[xX]\] /{c++} END{print c+0}' "$fixups")"
fi

echo "Fixups Check:"
echo "- prd.health.level: $level"
echo "- prd.health.score: $score"
echo "- fixups.file: $( [[ -f "$fixups" ]] && echo "present" || echo "missing" )"
echo "- fixups.checked: ${done_count}/${total}"

case "$level" in
  red)
    [[ -f "$fixups" ]] || die "PRD is RED but feature.fixups.md is missing. Run: vision gen-fixups $feature_dir"
    [[ "$total" -gt 0 ]] || die "PRD is RED but fixups checklist is empty. Re-generate: vision gen-fixups $feature_dir"
    [[ "$done_count" -gt 0 ]] || die "PRD is RED and no fixup item is completed (- [x]). Complete at least 1 item."
    echo "OK: fixups-check (red) -> at least 1 fixup completed"
    ;;
  yellow)
    if [[ ! -f "$fixups" ]]; then
      warn "PRD is YELLOW but feature.fixups.md is missing. Recommend: vision gen-fixups $feature_dir"
      exit 0
    fi
    if [[ "$done_count" -eq 0 ]]; then
      warn "PRD is YELLOW and 0 fixups completed. Recommend completing at least 1."
    else
      echo "OK: fixups-check (yellow) -> some fixups done"
    fi
    ;;
  green)
    echo "OK: fixups-check (green) -> no enforcement"
    ;;
  *)
    warn "Unknown PRD health level='$level' -> skipping enforcement"
    ;;
esac

echo "Fixups Check: done"
exit 0
