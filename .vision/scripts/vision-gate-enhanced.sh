#!/bin/bash
# Vision OS Gate - Enhanced with Design Quality Validation

echo "============================================================"
echo "VISION OS GATE - Phase 5.1 (Enhanced)"
echo "============================================================"

ISSUES=0

# 1. Backend Check
echo ""
echo "[1/6] Backend Files..."
for f in FEAT-FIN-001-market-data FEAT-FIN-002-trading-engine FEAT-FIN-003-risk-management FEAT-FIN-004-portfolio FEAT-FIN-005-compliance; do
    [ -f "features/$f/backend/main.py" ] && echo "  [OK] $f" || { echo "  [FAIL] $f"; ((ISSUES++)); }
done

# 2. Database Check
echo ""
echo "[2/6] Database Schemas..."
for f in FEAT-FIN-001-market-data FEAT-FIN-002-trading-engine FEAT-FIN-003-risk-management FEAT-FIN-004-portfolio FEAT-FIN-005-compliance; do
    [ -f "features/$f/database/schema.sql" ] && echo "  [OK] $f" || { echo "  [FAIL] $f"; ((ISSUES++)); }
done

# 3. Documentation Check
echo ""
echo "[3/6] Documentation..."
for f in FEAT-FIN-001-market-data FEAT-FIN-002-trading-engine FEAT-FIN-003-risk-management FEAT-FIN-004-portfolio FEAT-FIN-005-compliance; do
    [ -f "features/$f/shipped.md" ] && echo "  [OK] $f/shipped.md" || { echo "  [FAIL] $f/shipped.md"; ((ISSUES++)); }
done

# 4. Design Quality Check (NEW)
echo ""
echo "[4/6] Design Quality..."
if [ -f "features/FEAT-FIN-DASHBOARD/trading-dashboard.html" ]; then
    echo "  [OK] Dashboard exists"
    python .vision/scripts/validate-dashboard-design.py > /dev/null 2>&1
    [ $? -eq 0 ] && echo "  [OK] Design: WORLD-CLASS" || { echo "  [FAIL] Design quality"; ((ISSUES++)); }
else
    echo "  [FAIL] Dashboard missing"
    ((ISSUES++))
fi

# 5. Tests Check
echo ""
echo "[5/6] Tests..."
[ -f "features/test_phase_5_1_complete.py" ] && echo "  [OK] Integration tests" || echo "  [WARN] Tests missing"

# 6. Deployment Check
echo ""
echo "[6/6] Deployment..."
[ -f "features/phase-5.1-integrated-deployment.yml" ] && echo "  [OK] Deployment config" || { echo "  [FAIL] Deployment missing"; ((ISSUES++)); }

# Result
echo ""
echo "============================================================"
if [ $ISSUES -eq 0 ]; then
    echo "GATE: PASS (0 issues)"
    echo "============================================================"
    exit 0
else
    echo "GATE: FAIL ($ISSUES issues)"
    echo "============================================================"
    exit 1
fi
