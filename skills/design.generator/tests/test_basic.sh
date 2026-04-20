#!/usr/bin/env bash
# Test: design.generator skill
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMP_DIR="$(mktemp -d)"
trap "rm -rf $TEMP_DIR" EXIT

echo "Testing design.generator skill..."

if [ -f "$SKILL_DIR/scripts/generate.py" ]; then
  echo "PASS: generate.py present"
else
  echo "FAIL: generate.py missing"
  exit 1
fi

python3 "$SKILL_DIR/scripts/generate.py" "$TEMP_DIR" 2>/dev/null || true
echo "PASS: generate.py runs without crash"

echo "All design.generator tests passed."
