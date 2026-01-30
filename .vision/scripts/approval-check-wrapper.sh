#!/usr/bin/env bash
# Approval Check Wrapper for Windows
# Calls PowerShell script for approval validation

FEATURE_DIR="${VISION_FEATURE_DIR:-}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "$FEATURE_DIR" ]]; then
    echo "No VISION_FEATURE_DIR set, skipping approval check"
    exit 0
fi

# Call PowerShell script
powershell -ExecutionPolicy Bypass -File "$SCRIPT_DIR/approval-check-simple.ps1" -FeatureDir "$FEATURE_DIR"