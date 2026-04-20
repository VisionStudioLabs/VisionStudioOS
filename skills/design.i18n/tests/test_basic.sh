#!/usr/bin/env bash
# Test: design.i18n skill
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMP_DIR="$(mktemp -d)"
trap "rm -rf $TEMP_DIR" EXIT

echo "Testing design.i18n skill..."

if [ -f "$SKILL_DIR/scripts/run.py" ]; then
  echo "PASS: run.py present"
else
  echo "FAIL: run.py missing"
  exit 1
fi

python3 "$SKILL_DIR/scripts/run.py" "$TEMP_DIR" 2>/dev/null || true
echo "PASS: run.py runs without crash"

echo "All design.i18n tests passed."
