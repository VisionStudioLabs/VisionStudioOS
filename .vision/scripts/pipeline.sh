#!/usr/bin/env bash
# Vision OS Pipeline Launcher (Cross-platform)
# Redirects to Python implementation

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$SCRIPT_DIR/pipeline-enhanced.py" "$@"
