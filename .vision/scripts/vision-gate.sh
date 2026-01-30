#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SCRIPTS="$ROOT/.vision/scripts"

echo "== Vision Gate =="
echo "Root: $ROOT"

run () {
  local name="$1"
  local script="$2"

  echo ""
  echo "-- [$name] --"

  set +e
  bash "$SCRIPTS/$script"
  rc=$?
  set -e

  if [[ $rc -ne 0 ]]; then
    echo "❌ FAIL: $name (exit=$rc)"
    exit $rc
  fi

  echo "OK: $name"
}

# Order matters:
# - sync templates first (prevents here-doc / corruption issues)
# - yaml sanity (skill specs)
# - fixups check (quality enforcement per feature via VISION_FEATURE_DIR)
run "env" validate-env.sh
run "sync" sync-templates.sh
run "format" format-check.sh
run "secrets" scan-secrets.sh
run "portability" portability-check.sh
run "yaml-sanity" yaml-sanity.sh
run "fixups" fixups-check.sh
run "approval" approval-check-wrapper.sh
run "shipped" shipped-check.sh
run "smoke" smoke-test.sh

# Generate standardized gate reports
echo ""
echo "-- [reports] --"
python "$SCRIPTS/gate-report-aggregator.py"
echo "OK: reports"

# E2E pipeline validation (optional)
if [[ -n "${VISION_FEATURE_DIR:-}" ]]; then
    echo ""
    echo "-- [e2e-pipeline] --"
    powershell -ExecutionPolicy Bypass -File "$SCRIPTS/pipeline-e2e.ps1" -FeatureDir "$VISION_FEATURE_DIR"
    echo "OK: e2e-pipeline"
fi

echo ""
echo "✅ PASS: Vision Gate"
