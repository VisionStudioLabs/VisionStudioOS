#!/usr/bin/env bash
# Test script for prd.normalize skill

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEST_DIR="$SKILL_DIR/tests"
TEMP_DIR="$TEST_DIR/temp"

echo "Testing PRD Normalize Skill..."

# Setup
mkdir -p "$TEMP_DIR"
cd "$TEMP_DIR"

# Test 1: Valid PRD
echo "Test 1: Valid PRD"
cat > feature.spec.md << 'EOF'
# Feature Spec

## Problem
Users cannot log in to the system due to authentication issues.

## Solution
Implement OAuth 2.0 authentication with Google and GitHub providers.
This will provide secure, standardized authentication flow.

## Acceptance Criteria
- Users can log in with Google account
- Users can log in with GitHub account  
- Session persists for 24 hours
- Logout functionality works correctly

## User Stories
- As a user, I want to log in with my Google account
- As a user, I want to log in with my GitHub account

## Test Plan
- Unit tests for OAuth handlers
- Integration tests for login flow
- E2E tests for complete user journey

## Dependencies
- OAuth 2.0 libraries
- Google OAuth API
- GitHub OAuth API
EOF

export VISION_FEATURE_DIR="$TEMP_DIR"
python "$SKILL_DIR/scripts/normalize.py"

if [[ -f "feature.prd.report.json" ]]; then
    HEALTH=$(python -c "import json; print(json.load(open('feature.prd.report.json'))['health'])")
    echo "✅ Test 1 PASS: Health = $HEALTH"
else
    echo "❌ Test 1 FAIL: No report generated"
    exit 1
fi

# Test 2: Incomplete PRD
echo "Test 2: Incomplete PRD"
rm -f feature.prd.report.json feature.fixups.md

cat > feature.spec.md << 'EOF'
# Feature Spec

## Problem
Login issues

## Solution
Fix it
EOF

python "$SKILL_DIR/scripts/normalize.py"

if [[ -f "feature.prd.report.json" ]]; then
    HEALTH=$(python -c "import json; print(json.load(open('feature.prd.report.json'))['health'])")
    if [[ "$HEALTH" == "RED" ]]; then
        echo "✅ Test 2 PASS: Correctly identified RED health"
    else
        echo "❌ Test 2 FAIL: Expected RED, got $HEALTH"
        exit 1
    fi
else
    echo "❌ Test 2 FAIL: No report generated"
    exit 1
fi

# Test 3: Missing PRD
echo "Test 3: Missing PRD"
rm -f feature.spec.md feature.prd.report.json

python "$SKILL_DIR/scripts/normalize.py"

if [[ -f "feature.prd.report.json" ]]; then
    HEALTH=$(python -c "import json; print(json.load(open('feature.prd.report.json'))['health'])")
    if [[ "$HEALTH" == "ERROR" ]]; then
        echo "✅ Test 3 PASS: Correctly handled missing PRD"
    else
        echo "❌ Test 3 FAIL: Expected ERROR, got $HEALTH"
        exit 1
    fi
else
    echo "❌ Test 3 FAIL: No report generated for error case"
    exit 1
fi

# Cleanup
cd "$SKILL_DIR"
rm -rf "$TEMP_DIR"

echo "✅ All tests passed!"
echo "Coverage: Basic normalization, quality scoring, error handling"