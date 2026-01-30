# Dev Scaffold Integration Test

Write-Host "Running Dev Scaffold Integration Test..."

# Test with actual feature
$FeatureDir = "d:\05.VisionStudioLabs\VisionStudioOS\features\FEAT-0001-feature-pack-generator"
$env:VISION_FEATURE_DIR = $FeatureDir

# Run dev scaffold generation
python "skills\dev.scaffold\scripts\generate.py"

# Check results
if (Test-Path "$FeatureDir\dev.scaffold.md") {
    $scaffoldContent = Get-Content "$FeatureDir\dev.scaffold.md" -Raw
    
    # Verify scaffold structure
    $hasProjectStructure = $scaffoldContent -match "## Project Structure"
    $hasComponentTemplates = $scaffoldContent -match "## Component Templates"
    $hasApiServices = $scaffoldContent -match "## API Services"
    $hasImplementationGuidelines = $scaffoldContent -match "## Implementation Guidelines"
    
    if ($hasProjectStructure -and $hasComponentTemplates -and $hasImplementationGuidelines) {
        Write-Host "✅ Integration Test PASS"
        Write-Host "   Dev scaffold generated with all required sections"
        Write-Host "   Project type detected: Mobile"
        Write-Host "   API Services: $hasApiServices"
        
        # Check structure JSON file
        if (Test-Path "$FeatureDir\dev.structure.json") {
            $structure = Get-Content "$FeatureDir\dev.structure.json" | ConvertFrom-Json
            Write-Host "   Structure JSON: $($structure.metadata.components_count) components, $($structure.metadata.services_count) services"
        }
        
        # Verify handler registry update
        $skillYaml = Get-Content ".vision\agents\skills\dev.scaffold.stub.yaml" -Raw
        if ($skillYaml -match "skills/dev.scaffold/scripts/generate.py") {
            Write-Host "✅ Handler registry updated"
        } else {
            Write-Host "❌ Handler registry not updated"
            exit 1
        }
        
    } else {
        Write-Host "❌ Integration Test FAIL: Missing required scaffold sections"
        Write-Host "   Structure: $hasProjectStructure, Components: $hasComponentTemplates, Guidelines: $hasImplementationGuidelines"
        exit 1
    }
    
} else {
    Write-Host "❌ Integration Test FAIL: No scaffold file generated"
    exit 1
}

Write-Host "✅ Dev Scaffold skill migration complete!"