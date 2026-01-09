#!/usr/bin/env bash
set -euo pipefail

echo "Sync templates -> active OS files..."

# Ensure dirs
mkdir -p .vision/agents/skills

# Copy canonical templates (overwrite)
cp .vision/templates/skills/tasks.generate.yaml .vision/agents/skills/tasks.generate.yaml
cp .vision/templates/skills/prd.normalize.yaml .vision/agents/skills/prd.normalize.yaml

echo "sync ok"
