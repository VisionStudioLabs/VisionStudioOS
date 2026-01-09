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

run "env" validate-env.sh
run "sync" sync-templates.sh
run "format" format-check.sh
run "secrets" scan-secrets.sh
run "portability" portability-check.sh
run "yaml-sanity" yaml-sanity.sh
run "smoke" smoke-test.sh

echo ""
echo "PASS: Vision Gate"

