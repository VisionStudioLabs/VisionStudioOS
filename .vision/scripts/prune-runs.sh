#!/usr/bin/env bash
# Artifact Retention: Keep last 10 runs, delete rest
# Usage: bash .vision/scripts/prune-runs.sh

set -e

RUNS_DIR=".vision/runs"

if [ ! -d "$RUNS_DIR" ]; then
    echo "No runs directory found at $RUNS_DIR"
    exit 0
fi

# Count current runs
CURRENT_COUNT=$(ls -1 "$RUNS_DIR" 2>/dev/null | wc -l)
echo "Current runs: $CURRENT_COUNT"

if [ "$CURRENT_COUNT" -le 10 ]; then
    echo "✅ Run count within limit (≤10)"
    exit 0
fi

# Keep last 10 runs, delete rest
echo "🧹 Pruning old runs (keeping last 10)..."
cd "$RUNS_DIR"
ls -t | tail -n +11 | xargs rm -rf
cd - > /dev/null

NEW_COUNT=$(ls -1 "$RUNS_DIR" 2>/dev/null | wc -l)
echo "✅ Pruned: $CURRENT_COUNT → $NEW_COUNT runs"