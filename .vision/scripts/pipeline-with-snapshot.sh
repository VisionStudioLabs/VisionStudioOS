#!/usr/bin/env bash
# Pipeline wrapper with auto-snapshot

set -euo pipefail

FEATURE_DIR="${1:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Create snapshot before pipeline
echo "📸 Creating snapshot..."
RUN_ID=$(python3 "$SCRIPT_DIR/snapshot-manager.py" create "$FEATURE_DIR" | grep "Snapshot created:" | awk '{print $3}')

echo "🔄 Running pipeline..."
echo "   Run ID: $RUN_ID"
echo ""

# Run actual pipeline
if bash "$SCRIPT_DIR/pipeline-e2e.sh" "$FEATURE_DIR"; then
    echo ""
    echo "✅ Pipeline succeeded"
    echo "📸 Snapshot: $RUN_ID (kept for rollback)"
else
    echo ""
    echo "❌ Pipeline failed"
    echo "⏮️  Rollback available: vision rollback $RUN_ID"
    exit 1
fi
