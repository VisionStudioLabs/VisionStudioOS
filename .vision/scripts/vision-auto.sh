#!/usr/bin/env bash
# Hybrid Vision OS - CLI Wrapper
# Usage: vision auto <feature_dir> [--mode <mode>]

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SCRIPTS="$ROOT/.vision/scripts"

# Default values
MODE="balanced"
FEATURE_DIR=""

# Parse arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --mode)
            MODE="$2"
            shift 2
            ;;
        --help|-h)
            echo "Hybrid Vision OS - Autonomous Execution"
            echo ""
            echo "Usage: vision auto <feature_dir> [--mode <mode>]"
            echo ""
            echo "Modes:"
            echo "  safe      - 4 approvals, 7 minutes (new users)"
            echo "  balanced  - 2-3 approvals, 5 minutes (default)"
            echo "  turbo     - 0-1 approvals, 3 minutes (experienced)"
            echo "  full-auto - 0 approvals, 3 minutes (CI/CD)"
            echo ""
            echo "Examples:"
            echo "  vision auto features/FEAT-0001"
            echo "  vision auto features/FEAT-0001 --mode turbo"
            echo "  vision auto . --mode safe"
            exit 0
            ;;
        *)
            if [[ -z "$FEATURE_DIR" ]]; then
                FEATURE_DIR="$1"
            else
                echo "Error: Unknown argument $1"
                exit 1
            fi
            shift
            ;;
    esac
done

# Validate feature directory
if [[ -z "$FEATURE_DIR" ]]; then
    echo "Error: Feature directory required"
    echo "Usage: vision auto <feature_dir> [--mode <mode>]"
    exit 1
fi

if [[ ! -d "$FEATURE_DIR" ]]; then
    echo "Error: Feature directory not found: $FEATURE_DIR"
    exit 1
fi

# Validate mode
case $MODE in
    safe|balanced|turbo|full-auto)
        ;;
    *)
        echo "Error: Invalid mode '$MODE'"
        echo "Valid modes: safe, balanced, turbo, full-auto"
        exit 1
        ;;
esac

# Convert to absolute path
FEATURE_DIR="$(cd "$FEATURE_DIR" && pwd)"

echo "🤖 Starting Hybrid Vision OS"
echo "Feature: $(basename "$FEATURE_DIR")"
echo "Mode: $MODE"
echo ""

# Execute hybrid orchestrator
python "$SCRIPTS/hybrid-orchestrator.py" "$FEATURE_DIR" "$MODE"