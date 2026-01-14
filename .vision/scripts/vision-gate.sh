#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SCRIPTS="$ROOT/.vision/scripts"

echo "== Vision Gate =="
echo "Root: $ROOT"

run () {
  echo ""
  echo "-- [$1] --"
  bash "$SCRIPTS/$2"
  echo "OK: $1"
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
run "smoke" smoke-test.sh

echo ""
echo "✅ PASS: Vision Gate"
