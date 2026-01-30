# PRD Normalize Integration Test

Write-Host "Running PRD Normalize Integration Test..."

# Test with actual feature
$FeatureDir = "d:\05.VisionStudioLabs\VisionStudioOS\features\FEAT-0001-feature-pack-generator"
$env:VISION_FEATURE_DIR = $FeatureDir

# Run normalization
python "skills\prd.normalize\scripts\normalize.py"

# Check results
if (Test-Path "$FeatureDir\feature.prd.report.json") {
    $report = Get-Content "$FeatureDir\feature.prd.report.json" | ConvertFrom-Json
    Write-Host "✅ Integration Test PASS"
    Write-Host "   Health: $($report.health)"
    Write-Host "   Score: $($report.score)"
    Write-Host "   Warnings: $($report.warnings.Count)"
    
    # Verify handler registry update
    $skillYaml = Get-Content ".vision\agents\skills\prd.normalize.yaml" -Raw
    if ($skillYaml -match "skills/prd.normalize/scripts/normalize.py") {
        Write-Host "✅ Handler registry updated"
    } else {
        Write-Host "❌ Handler registry not updated"
        exit 1
    }
    
} else {
    Write-Host "❌ Integration Test FAIL: No report generated"
    exit 1
}

Write-Host "✅ PRD Normalize skill migration complete!"