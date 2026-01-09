#!/usr/bin/env bash
set -euo pipefail

echo "YAML sanity..."

# basic check: must contain required keys for skill yamls
for f in .vision/agents/skills/*.yaml; do
  echo "checking $f"
  grep -q "^id:" "$f" || { echo "missing id in $f"; exit 1; }
  grep -q "^handler:" "$f" || { echo "missing handler in $f"; exit 1; }
  grep -q "^engine:" "$f" || { echo "missing engine in $f"; exit 1; }
done

echo "yaml sanity ok"
