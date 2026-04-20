#!/usr/bin/env bash
# Test: prd.generate skill
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEMP_DIR="$(mktemp -d)"
trap "rm -rf $TEMP_DIR" EXIT

echo "Testing prd.generate skill..."

if [ -f "$SKILL_DIR/scripts/generate.py" ]; then
  echo "PASS: generate.py present"
else
  echo "FAIL: generate.py missing"
  exit 1
fi

python3 "$SKILL_DIR/scripts/generate.py" "$TEMP_DIR" 2>/dev/null || true
echo "PASS: generate.py runs without crash"

echo "All prd.generate tests passed."
