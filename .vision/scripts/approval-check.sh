#!/usr/bin/env bash
# Approval Check Script
# Ensures high-risk features have proper approval before execution

set -euo pipefail

FEATURE_DIR="${VISION_FEATURE_DIR:-}"
POLICY_FILE=".vision/execution/policy.yaml"

check_approval_required() {
    local feature_dir="$1"
    local feature_name=$(basename "$feature_dir")
    
    # Check if feature has high/critical risk level
    if [[ -f "$feature_dir/feature.prd.md" ]]; then
        # Extract risk indicators from PRD
        if grep -q -i "high.*risk\|critical.*risk\|security.*impact\|destructive" "$feature_dir/feature.prd.md"; then
            return 0  # Approval required
        fi
    fi
    
    # Check policy.yaml for risk level
    if [[ -f "$POLICY_FILE" ]]; then
        # Simple risk check - in real implementation, parse YAML properly
        if grep -q "high\|critical" "$POLICY_FILE"; then
            return 0  # Approval required for high/critical
        fi
    fi
    
    return 1  # No approval required
}

check_approval_exists() {
    local feature_dir="$1"
    local approval_file="$feature_dir/feature.approval.md"
    
    if [[ ! -f "$approval_file" ]]; then
        return 1  # No approval file
    fi
    
    # Check if approval is properly filled out
    if grep -q "{APPROVER_NAME}\|{APPROVAL_DATE}\|{APPROVAL_ID}" "$approval_file"; then
        return 1  # Template not filled
    fi
    
    # Check if approval is not expired
    local expiry_date=$(grep "Valid Until:" "$approval_file" | cut -d'`' -f2 || echo "")
    if [[ -n "$expiry_date" ]]; then
        local current_date=$(date +%Y-%m-%d)
        if [[ "$current_date" > "$expiry_date" ]]; then
            return 1  # Expired approval
        fi
    fi
    
    return 0  # Valid approval exists
}

main() {
    echo "Checking approval requirements..."
    
    if [[ -z "$FEATURE_DIR" ]]; then
        echo "No VISION_FEATURE_DIR set, skipping approval check"
        exit 0
    fi
    
    if [[ ! -d "$FEATURE_DIR" ]]; then
        echo "Feature directory not found: $FEATURE_DIR"
        exit 1
    fi
    
    local feature_name=$(basename "$FEATURE_DIR")
    echo "Checking feature: $feature_name"
    
    if check_approval_required "$FEATURE_DIR"; then
        echo "High-risk feature detected, approval required"
        
        if check_approval_exists "$FEATURE_DIR"; then
            echo "✅ Valid approval found"
            exit 0
        else
            echo "❌ FAIL: High-risk feature requires approval"
            echo ""
            echo "Required: $FEATURE_DIR/feature.approval.md"
            echo "Template: .vision/templates/feature/feature.approval.md"
            echo ""
            echo "Action: Get approval from authorized approver before proceeding"
            exit 1
        fi
    else
        echo "✅ Low-risk feature, no approval required"
        exit 0
    fi
}

main "$@"