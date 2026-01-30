# Tasks Generate Integration Test

Write-Host "Running Tasks Generate Integration Test..."

# Test with actual feature
$FeatureDir = "d:\05.VisionStudioLabs\VisionStudioOS\features\FEAT-0001-feature-pack-generator"
$env:VISION_FEATURE_DIR = $FeatureDir

# Run task generation
python "skills\tasks.generate\scripts\generate.py"

# Check results
if (Test-Path "$FeatureDir\feature.tasks.md") {
    $tasksContent = Get-Content "$FeatureDir\feature.tasks.md" -Raw
    
    # Verify task structure
    $hasPlanning = $tasksContent -match "PLAN-\d{3}"
    $hasDevelopment = $tasksContent -match "DEV-\d{3}"
    $hasTesting = $tasksContent -match "TEST-\d{3}"
    $hasDocumentation = $tasksContent -match "DOC-\d{3}"
    
    if ($hasPlanning -and $hasDevelopment -and $hasTesting -and $hasDocumentation) {
        Write-Host "✅ Integration Test PASS"
        Write-Host "   Tasks generated with all required types"
        
        # Check dependencies file
        if (Test-Path "$FeatureDir\feature.dependencies.json") {
            $deps = Get-Content "$FeatureDir\feature.dependencies.json" | ConvertFrom-Json
            Write-Host "   Dependencies: $($deps.edges.Count) edges, $($deps.nodes.Count) nodes"
        }
        
        # Verify handler registry update
        $skillYaml = Get-Content ".vision\agents\skills\tasks.generate.yaml" -Raw
        if ($skillYaml -match "skills/tasks.generate/scripts/generate.py") {
            Write-Host "✅ Handler registry updated"
        } else {
            Write-Host "❌ Handler registry not updated"
            exit 1
        }
        
    } else {
        Write-Host "❌ Integration Test FAIL: Missing required task types"
        Write-Host "   Planning: $hasPlanning, Dev: $hasDevelopment, Test: $hasTesting, Doc: $hasDocumentation"
        exit 1
    }
    
} else {
    Write-Host "❌ Integration Test FAIL: No tasks file generated"
    exit 1
}

Write-Host "✅ Tasks Generate skill migration complete!"