#!/usr/bin/env bash
set -euo pipefail

echo "Sync templates -> active OS files..."

mkdir -p .vision/agents/skills
mkdir -p .vision/agents/roles
mkdir -p .vision/templates/skills
mkdir -p .vision/templates/roles

# Skills: canonical templates -> agents
cp .vision/templates/skills/*.yaml .vision/agents/skills/ 2>/dev/null || true

# Roles: canonical templates -> agents
cp .vision/templates/roles/*.yaml .vision/agents/roles/ 2>/dev/null || true

echo "sync ok"
