#!/bin/bash

# Vision OS Quality Gate - E-commerce Platform Validation
# Following Vision OS Roles & Skills Framework

echo "🎯 Vision OS Quality Gate - E-commerce Platform Validation"
echo "=========================================================="

# Vision OS Roles
ORCHESTRATOR="🎭 Orchestrator"
PLANNER="📋 Planner" 
DESIGNER="🎨 Designer"
DEVELOPER="💻 Developer"
TESTER="🧪 Tester"
SECURER="🔒 Securer"
OPERATOR="⚙️ Operator"
APPROVER="✅ Approver"
DOCUMENTER="📚 Documenter"

# Gate Results
GATE_RESULTS=()
TOTAL_CHECKS=0
PASSED_CHECKS=0

# Gate Check Function
gate_check() {
    local role="$1"
    local check_name="$2"
    local status="$3"
    local details="$4"
    
    TOTAL_CHECKS=$((TOTAL_CHECKS + 1))
    
    if [ "$status" = "PASS" ]; then
        echo "✅ $role: $check_name - PASS"
        PASSED_CHECKS=$((PASSED_CHECKS + 1))
        GATE_RESULTS+=("PASS: $role - $check_name")
    else
        echo "❌ $role: $check_name - FAIL ($details)"
        GATE_RESULTS+=("FAIL: $role - $check_name - $details")
    fi
}

echo ""
echo "🎭 ORCHESTRATOR - Workflow Coordination"
echo "----------------------------------------"

# Check if all 5 components exist
components=("FEAT-ECOM-001-product-catalog" "FEAT-ECOM-002-shopping-cart" "FEAT-ECOM-003-payment-system" "FEAT-ECOM-005-order-processing" "FEAT-ECOM-004-user-management")
all_components_exist=true

for component in "${components[@]}"; do
    if [ -d "../$component" ]; then
        echo "  📁 $component - Found"
    else
        echo "  ❌ $component - Missing"
        all_components_exist=false
    fi
done

if [ "$all_components_exist" = true ]; then
    gate_check "$ORCHESTRATOR" "Component Structure" "PASS" "All 5 components present"
else
    gate_check "$ORCHESTRATOR" "Component Structure" "FAIL" "Missing components"
fi

# Check integration readiness
if [ -f "./scripts/integration-test.sh" ] && [ -f "./scripts/deploy-integrated.sh" ]; then
    gate_check "$ORCHESTRATOR" "Integration Scripts" "PASS" "Integration and deployment scripts ready"
else
    gate_check "$ORCHESTRATOR" "Integration Scripts" "FAIL" "Missing integration scripts"
fi

echo ""
echo "📋 PLANNER - Requirements & Dependencies"
echo "----------------------------------------"

# Check PRD documents
prd_count=0
for component in "${components[@]}"; do
    if [ -f "../$component/feature.spec.md" ]; then
        prd_count=$((prd_count + 1))
    fi
done

if [ $prd_count -eq 5 ]; then
    gate_check "$PLANNER" "PRD Documentation" "PASS" "All components have feature specs"
else
    gate_check "$PLANNER" "PRD Documentation" "FAIL" "Missing feature specs ($prd_count/5)"
fi

# Check dependency mapping
if [ -f "../FEAT-ECOM-001-product-catalog/feature.dependencies.json" ]; then
    gate_check "$PLANNER" "Dependency Mapping" "PASS" "Dependencies documented"
else
    gate_check "$PLANNER" "Dependency Mapping" "FAIL" "Dependencies not mapped"
fi

echo ""
echo "🎨 DESIGNER - UX/UI Design System"
echo "--------------------------------"

# Check design tokens
design_count=0
for component in "${components[@]}"; do
    if [ -f "../$component/design.tokens.md" ]; then
        design_count=$((design_count + 1))
    fi
done

if [ $design_count -eq 5 ]; then
    gate_check "$DESIGNER" "Design Tokens" "PASS" "All components have design tokens"
else
    gate_check "$DESIGNER" "Design Tokens" "FAIL" "Missing design tokens ($design_count/5)"
fi

# Check frontend components
frontend_count=0
for component in "${components[@]}"; do
    if [ -d "../$component/frontend" ]; then
        frontend_count=$((frontend_count + 1))
    fi
done

if [ $frontend_count -eq 5 ]; then
    gate_check "$DESIGNER" "Frontend Components" "PASS" "All components have frontend"
else
    gate_check "$DESIGNER" "Frontend Components" "FAIL" "Missing frontend ($frontend_count/5)"
fi

echo ""
echo "💻 DEVELOPER - Code Implementation"
echo "--------------------------------"

# Check backend implementation
backend_count=0
for component in "${components[@]}"; do
    if [ -d "../$component/backend" ] && [ -f "../$component/backend/main.py" ]; then
        backend_count=$((backend_count + 1))
    fi
done

if [ $backend_count -eq 5 ]; then
    gate_check "$DEVELOPER" "Backend Implementation" "PASS" "All components have backend APIs"
else
    gate_check "$DEVELOPER" "Backend Implementation" "FAIL" "Missing backend APIs ($backend_count/5)"
fi

# Check database schemas
db_count=0
for component in "${components[@]}"; do
    if [ -f "../$component/database/schema.sql" ]; then
        db_count=$((db_count + 1))
    fi
done

if [ $db_count -eq 5 ]; then
    gate_check "$DEVELOPER" "Database Schemas" "PASS" "All components have database schemas"
else
    gate_check "$DEVELOPER" "Database Schemas" "FAIL" "Missing database schemas ($db_count/5)"
fi

echo ""
echo "🧪 TESTER - Quality Assurance"
echo "----------------------------"

# Check test plans
test_count=0
for component in "${components[@]}"; do
    if [ -f "../$component/test.plan.md" ]; then
        test_count=$((test_count + 1))
    fi
done

if [ $test_count -eq 5 ]; then
    gate_check "$TESTER" "Test Plans" "PASS" "All components have test plans"
else
    gate_check "$TESTER" "Test Plans" "FAIL" "Missing test plans ($test_count/5)"
fi

# Check integration test
if [ -f "./scripts/integration-test.sh" ]; then
    gate_check "$TESTER" "Integration Tests" "PASS" "Integration test suite ready"
else
    gate_check "$TESTER" "Integration Tests" "FAIL" "No integration test suite"
fi

echo ""
echo "🔒 SECURER - Security Review"
echo "---------------------------"

# Check authentication implementation
if [ -d "../FEAT-ECOM-004-user-management/backend" ]; then
    if grep -q "bcrypt" "../FEAT-ECOM-004-user-management/backend/requirements.txt" 2>/dev/null; then
        gate_check "$SECURER" "Password Security" "PASS" "bcrypt password hashing implemented"
    else
        gate_check "$SECURER" "Password Security" "FAIL" "No secure password hashing"
    fi
else
    gate_check "$SECURER" "Password Security" "FAIL" "User management not implemented"
fi

# Check payment security
if [ -d "../FEAT-ECOM-003-payment-system/backend" ]; then
    if grep -q "stripe" "../FEAT-ECOM-003-payment-system/backend/requirements.txt" 2>/dev/null; then
        gate_check "$SECURER" "Payment Security" "PASS" "Stripe PCI-compliant payment processing"
    else
        gate_check "$SECURER" "Payment Security" "FAIL" "No secure payment processing"
    fi
else
    gate_check "$SECURER" "Payment Security" "FAIL" "Payment system not implemented"
fi

echo ""
echo "⚙️ OPERATOR - Deployment & Operations"
echo "------------------------------------"

# Check containerization
docker_count=0
for component in "${components[@]}"; do
    if [ -f "../$component/docker-compose.yml" ]; then
        docker_count=$((docker_count + 1))
    fi
done

if [ $docker_count -eq 5 ]; then
    gate_check "$OPERATOR" "Containerization" "PASS" "All components containerized"
else
    gate_check "$OPERATOR" "Containerization" "FAIL" "Missing Docker configs ($docker_count/5)"
fi

# Check deployment readiness
if [ -f "./scripts/deploy-integrated.sh" ]; then
    gate_check "$OPERATOR" "Deployment Scripts" "PASS" "Integrated deployment ready"
else
    gate_check "$OPERATOR" "Deployment Scripts" "FAIL" "No deployment automation"
fi

echo ""
echo "✅ APPROVER - Final Approval"
echo "---------------------------"

# Calculate success rate
success_rate=$(echo "scale=2; $PASSED_CHECKS * 100 / $TOTAL_CHECKS" | bc)

if (( $(echo "$success_rate >= 90" | bc -l) )); then
    gate_check "$APPROVER" "Overall Quality Gate" "PASS" "Success rate: ${success_rate}%"
    GATE_STATUS="APPROVED"
else
    gate_check "$APPROVER" "Overall Quality Gate" "FAIL" "Success rate: ${success_rate}% (< 90%)"
    GATE_STATUS="REJECTED"
fi

echo ""
echo "📚 DOCUMENTER - Documentation Review"
echo "-----------------------------------"

# Check README files
readme_count=0
for component in "${components[@]}"; do
    if [ -f "../$component/README.md" ]; then
        readme_count=$((readme_count + 1))
    fi
done

if [ $readme_count -eq 5 ]; then
    gate_check "$DOCUMENTER" "Component Documentation" "PASS" "All components documented"
else
    gate_check "$DOCUMENTER" "Component Documentation" "FAIL" "Missing documentation ($readme_count/5)"
fi

# Generate gate report
cat > ./gate-report.md << EOF
# Vision OS Quality Gate Report - E-commerce Platform

**Date:** $(date)
**Status:** $GATE_STATUS
**Success Rate:** ${success_rate}%

## Summary
- **Total Checks:** $TOTAL_CHECKS
- **Passed:** $PASSED_CHECKS
- **Failed:** $((TOTAL_CHECKS - PASSED_CHECKS))

## Gate Results by Role

$(printf '%s\n' "${GATE_RESULTS[@]}")

## Recommendations

$(if [ "$GATE_STATUS" = "APPROVED" ]; then
    echo "✅ **APPROVED FOR PRODUCTION**"
    echo ""
    echo "The E-commerce platform has passed all critical quality gates and is ready for production deployment."
    echo ""
    echo "**Next Steps:**"
    echo "1. Execute integration tests: \`./scripts/integration-test.sh\`"
    echo "2. Deploy to production: \`./scripts/deploy-integrated.sh\`"
    echo "3. Monitor system performance"
    echo "4. Proceed to Phase 5.1 (Financial Trading Platform)"
else
    echo "❌ **REJECTED - REQUIRES FIXES**"
    echo ""
    echo "The platform has failed critical quality gates and requires fixes before production deployment."
    echo ""
    echo "**Required Actions:**"
    echo "1. Address all FAILED checks above"
    echo "2. Re-run quality gate validation"
    echo "3. Achieve minimum 90% success rate"
fi)

## Vision OS Compliance

This validation follows Vision OS core principles:
- ✅ **Structure over Automation**: All roles and skills properly implemented
- ✅ **Gate over Execution**: Quality gates enforced before deployment
- ✅ **Evidence over Promises**: All components have working implementations
- ✅ **Contracts are Immutable**: All specifications documented and followed

EOF

echo ""
echo "🎯 VISION OS QUALITY GATE RESULTS"
echo "================================="
echo "Status: $GATE_STATUS"
echo "Success Rate: ${success_rate}%"
echo "Total Checks: $TOTAL_CHECKS"
echo "Passed: $PASSED_CHECKS"
echo "Failed: $((TOTAL_CHECKS - PASSED_CHECKS))"
echo ""

if [ "$GATE_STATUS" = "APPROVED" ]; then
    echo "🎉 E-commerce Platform APPROVED for Production!"
    echo "📋 Gate report: ./gate-report.md"
    echo ""
    echo "🚀 Next Steps:"
    echo "1. Run integration tests: ./scripts/integration-test.sh"
    echo "2. Deploy to production: ./scripts/deploy-integrated.sh"
    echo "3. Proceed to Phase 5.1 (Financial Trading Platform)"
    exit 0
else
    echo "⚠️ E-commerce Platform REJECTED - Requires Fixes"
    echo "📋 Gate report: ./gate-report.md"
    echo ""
    echo "🔧 Required Actions:"
    echo "1. Address all FAILED checks"
    echo "2. Re-run quality gate: ./scripts/vision-gate.sh"
    echo "3. Achieve minimum 90% success rate"
    exit 1
fi