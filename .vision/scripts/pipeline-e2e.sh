#!/usr/bin/env bash
# E2E Pipeline Integration Script
# Chains all 6 migrated skills: PRD → Tasks → Fixups → Design → Dev → Test

set -euo pipefail

FEATURE_DIR="${VISION_FEATURE_DIR:-}"
SCRIPTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "$FEATURE_DIR" ]]; then
    echo "Error: VISION_FEATURE_DIR not set"
    exit 1
fi

if [[ ! -d "$FEATURE_DIR" ]]; then
    echo "Error: Feature directory not found: $FEATURE_DIR"
    exit 1
fi

echo "🚀 Starting E2E Pipeline for: $(basename "$FEATURE_DIR")"
echo "Feature Directory: $FEATURE_DIR"

# Performance tracking
START_TIME=$(date +%s)

# Step 1: PRD Normalize
echo ""
echo "📋 Step 1/6: PRD Normalize"
export VISION_FEATURE_DIR="$FEATURE_DIR"
python "$SCRIPTS_DIR/../skills/prd.normalize/scripts/normalize.py"

# Check PRD health before proceeding
if [[ -f "$FEATURE_DIR/feature.prd.report.json" ]]; then
    HEALTH=$(python -c "import json; print(json.load(open('$FEATURE_DIR/feature.prd.report.json'))['health'])")
    echo "PRD Health: $HEALTH"
    
    if [[ "$HEALTH" == "RED" ]]; then
        echo "⚠️  PRD health is RED - generating fixups"
        python "$SCRIPTS_DIR/../skills/fixups.generate/scripts/generate.py"
        echo "❌ Pipeline stopped: Please address fixups in feature.fixups.md"
        exit 1
    fi
else
    echo "❌ PRD normalization failed"
    exit 1
fi

# Step 2: Tasks Generate
echo ""
echo "📝 Step 2/6: Tasks Generate"
python "$SCRIPTS_DIR/../skills/tasks.generate/scripts/generate.py"

# Step 3: Design Tokens
echo ""
echo "🎨 Step 3/6: Design Tokens"
python "$SCRIPTS_DIR/../skills/design.tokens/scripts/generate.py"

# Step 4: Dev Scaffold
echo ""
echo "⚙️  Step 4/6: Dev Scaffold"
python "$SCRIPTS_DIR/../skills/dev.scaffold/scripts/generate.py"

# Step 5: Test Plan
echo ""
echo "🧪 Step 5/6: Test Plan"
python "$SCRIPTS_DIR/../skills/test.plan/scripts/generate.py"

# Step 6: Fixups Generate (final check)
echo ""
echo "🔧 Step 6/6: Final Fixups Check"
python "$SCRIPTS_DIR/../skills/fixups.generate/scripts/generate.py"

# Performance calculation
END_TIME=$(date +%s)
DURATION=$((END_TIME - START_TIME))

echo ""
echo "✅ E2E Pipeline Complete!"
echo "⏱️  Total Duration: ${DURATION}s"
echo ""
echo "📊 Generated Artifacts:"
echo "  - feature.prd.report.json (PRD analysis)"
echo "  - feature.tasks.md (Development tasks)"
echo "  - feature.dependencies.json (Task dependencies)"
echo "  - design.tokens.md (Design system)"
echo "  - design.system.json (Structured tokens)"
echo "  - dev.scaffold.md (Development guide)"
echo "  - dev.structure.json (Project structure)"
echo "  - test.plan.md (Test strategy)"
echo "  - test.cases.json (Test cases)"

# Check if all artifacts exist
ARTIFACTS=(
    "feature.prd.report.json"
    "feature.tasks.md"
    "feature.dependencies.json"
    "design.tokens.md"
    "design.system.json"
    "dev.scaffold.md"
    "dev.structure.json"
    "test.plan.md"
    "test.cases.json"
)

MISSING_COUNT=0
for artifact in "${ARTIFACTS[@]}"; do
    if [[ ! -f "$FEATURE_DIR/$artifact" ]]; then
        echo "⚠️  Missing: $artifact"
        ((MISSING_COUNT++))
    fi
done

if [[ $MISSING_COUNT -eq 0 ]]; then
    echo "🎉 All artifacts generated successfully!"
    
    # Performance target check
    if [[ $DURATION -le 30 ]]; then
        echo "🚀 Performance target achieved: ${DURATION}s ≤ 30s"
    else
        echo "⏰ Performance target missed: ${DURATION}s > 30s"
    fi
else
    echo "❌ Pipeline incomplete: $MISSING_COUNT artifacts missing"
    exit 1
fi