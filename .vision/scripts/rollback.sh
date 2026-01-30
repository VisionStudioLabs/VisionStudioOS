#!/usr/bin/env bash
# Vision Rollback - One-click rollback to previous state

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SNAPSHOT_SCRIPT="$SCRIPT_DIR/snapshot-manager.py"

if [ $# -lt 1 ]; then
    echo "Usage: vision rollback <run-id>"
    echo "       vision rollback list"
    echo ""
    echo "Rollback feature to previous snapshot (recovery time: ~10 seconds)"
    echo ""
    echo "Examples:"
    echo "  vision rollback 20260131-143022"
    echo "  vision rollback list"
    exit 1
fi

COMMAND="$1"

if [ "$COMMAND" = "list" ]; then
    python3 "$SNAPSHOT_SCRIPT" list .
    exit 0
fi

RUN_ID="$1"

echo "⏮️  Rolling back to: $RUN_ID"
echo ""

START_TIME=$(date +%s)

python3 "$SNAPSHOT_SCRIPT" rollback . "$RUN_ID"

END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

echo ""
echo "✅ Rollback complete in ${DURATION}s"
echo ""
echo "Next steps:"
echo "  1. Verify state: ls -la"
echo "  2. Run gate: bash .vision/scripts/vision-gate.sh"
echo "  3. Continue work"
