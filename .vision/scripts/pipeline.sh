#!/usr/bin/env bash
# Vision OS Pipeline Launcher (Cross-platform)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
python3 "$SCRIPT_DIR/pipeline.py" "$@"
