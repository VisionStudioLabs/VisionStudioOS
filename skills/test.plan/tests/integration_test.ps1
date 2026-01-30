# Test Plan Integration Test

Write-Host "Running Test Plan Integration Test..."

# Test with actual feature
$FeatureDir = "d:\05.VisionStudioLabs\VisionStudioOS\features\FEAT-0001-feature-pack-generator"
$env:VISION_FEATURE_DIR = $FeatureDir

# Run test plan generation
python "skills\test.plan\scripts\generate.py"

# Check results
if (Test-Path "$FeatureDir\test.plan.md") {
    $planContent = Get-Content "$FeatureDir\test.plan.md" -Raw
    
    # Verify test plan structure
    $hasUnitTests = $planContent -match "## Unit Tests"
    $hasIntegrationTests = $planContent -match "## Integration Tests"
    $hasUITests = $planContent -match "## UI Tests"
    $hasSecurityTests = $planContent -match "## Security Tests"
    $hasPerformanceTests = $planContent -match "## Performance Tests"
    $hasGuidelines = $planContent -match "## Test Execution Guidelines"
    
    if ($hasUnitTests -and $hasIntegrationTests -and $hasUITests -and $hasGuidelines) {
        Write-Host "✅ Integration Test PASS"
        Write-Host "   Test plan generated with all required sections"
        Write-Host "   Security tests: $hasSecurityTests"
        Write-Host "   Performance tests: $hasPerformanceTests"
        
        # Check test cases JSON file
        if (Test-Path "$FeatureDir\test.cases.json") {
            $cases = Get-Content "$FeatureDir\test.cases.json" | ConvertFrom-Json
            Write-Host "   Test cases JSON: $($cases.metadata.total_cases) cases, $($cases.metadata.categories.Count) categories"
        }
        
        # Verify handler registry update
        $skillYaml = Get-Content ".vision\agents\skills\test.plan.stub.yaml" -Raw
        if ($skillYaml -match "skills/test.plan/scripts/generate.py") {
            Write-Host "✅ Handler registry updated"
        } else {
            Write-Host "❌ Handler registry not updated"
            exit 1
        }
        
    } else {
        Write-Host "❌ Integration Test FAIL: Missing required test plan sections"
        Write-Host "   Unit: $hasUnitTests, Integration: $hasIntegrationTests, UI: $hasUITests, Guidelines: $hasGuidelines"
        exit 1
    }
    
} else {
    Write-Host "❌ Integration Test FAIL: No test plan file generated"
    exit 1
}

Write-Host "✅ Test Plan skill migration complete!"