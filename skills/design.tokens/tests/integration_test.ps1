# Design Tokens Integration Test

Write-Host "Running Design Tokens Integration Test..."

# Test with actual feature
$FeatureDir = "d:\05.VisionStudioLabs\VisionStudioOS\features\FEAT-0001-feature-pack-generator"
$env:VISION_FEATURE_DIR = $FeatureDir

# Run design tokens generation
python "skills\design.tokens\scripts\generate.py"

# Check results
if (Test-Path "$FeatureDir\design.tokens.md") {
    $tokensContent = Get-Content "$FeatureDir\design.tokens.md" -Raw
    
    # Verify token structure
    $hasColors = $tokensContent -match "## Colors"
    $hasTypography = $tokensContent -match "## Typography"
    $hasSpacing = $tokensContent -match "## Spacing"
    $hasContext = $tokensContent -match "Authentication"
    
    if ($hasColors -and $hasTypography -and $hasSpacing -and $hasContext) {
        Write-Host "✅ Integration Test PASS"
        Write-Host "   Design tokens generated with all required sections"
        Write-Host "   Context detected: Authentication"
        
        # Check system JSON file
        if (Test-Path "$FeatureDir\design.system.json") {
            $system = Get-Content "$FeatureDir\design.system.json" | ConvertFrom-Json
            Write-Host "   System JSON: $($system.metadata.total_tokens) tokens, $($system.metadata.categories.Count) categories"
        }
        
        # Verify handler registry update
        $skillYaml = Get-Content ".vision\agents\skills\design.tokens.stub.yaml" -Raw
        if ($skillYaml -match "skills/design.tokens/scripts/generate.py") {
            Write-Host "✅ Handler registry updated"
        } else {
            Write-Host "❌ Handler registry not updated"
            exit 1
        }
        
    } else {
        Write-Host "❌ Integration Test FAIL: Missing required token sections"
        Write-Host "   Colors: $hasColors, Typography: $hasTypography, Spacing: $hasSpacing, Context: $hasContext"
        exit 1
    }
    
} else {
    Write-Host "❌ Integration Test FAIL: No tokens file generated"
    exit 1
}

Write-Host "✅ Design Tokens skill migration complete!"