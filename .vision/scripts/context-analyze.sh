#!/usr/bin/env bash
# Vision Context Analyze - CLI wrapper for AI context optimization

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONTEXT_SCRIPT="$SCRIPT_DIR/../context/relevance-scorer.py"

if [ $# -lt 1 ]; then
    echo "Usage: vision context analyze <feature-dir>"
    echo ""
    echo "Analyzes PRD and recommends most relevant files for AI context"
    echo "Reduces token usage by ~40%"
    echo ""
    echo "Example:"
    echo "  vision context analyze features/FEAT-0001"
    exit 1
fi

FEATURE_DIR="$1"

if [ ! -d "$FEATURE_DIR" ]; then
    echo "Error: Feature directory not found: $FEATURE_DIR"
    exit 1
fi

if [ ! -f "$FEATURE_DIR/feature.spec.md" ]; then
    echo "Error: feature.spec.md not found in $FEATURE_DIR"
    exit 1
fi

echo "🔍 Analyzing context for: $FEATURE_DIR"
echo ""

python3 "$CONTEXT_SCRIPT" "$FEATURE_DIR"

echo ""
echo "✅ Analysis complete. See: $FEATURE_DIR/context.analysis.json"
