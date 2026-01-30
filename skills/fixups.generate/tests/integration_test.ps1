# Fixups Generate Integration Test

Write-Host "Running Fixups Generate Integration Test..."

# Test with actual feature
$FeatureDir = "d:\05.VisionStudioLabs\VisionStudioOS\features\FEAT-0001-feature-pack-generator"
$env:VISION_FEATURE_DIR = $FeatureDir

# Run fixup generation
python "skills\fixups.generate\scripts\generate.py"

# Since the PRD is GREEN, it should not generate fixups
$result = python "skills\fixups.generate\scripts\generate.py" 2>&1
if ($result -match "no fixups needed" -or $result -match "already GREEN") {
    Write-Host "✅ Integration Test PASS"
    Write-Host "   Correctly handled GREEN PRD (no fixups needed)"
    
    # Verify handler registry update
    $skillYaml = Get-Content ".vision\agents\skills\fixups.generate.yaml" -Raw
    if ($skillYaml -match "skills/fixups.generate/scripts/generate.py") {
        Write-Host "✅ Handler registry updated"
    } else {
        Write-Host "❌ Handler registry not updated"
        exit 1
    }
    
    # Test with a mock RED PRD to verify fixup generation works
    Write-Host "   Testing with mock RED PRD..."
    
    # Backup original report
    $originalReport = "$FeatureDir\feature.prd.report.json"
    $backupReport = "$FeatureDir\feature.prd.report.json.backup"
    Copy-Item $originalReport $backupReport
    
    # Create mock RED report
    @"
{
  "health": "RED",
  "score": 40,
  "sections": {
    "problem": "PASS",
    "solution": "MISSING",
    "acceptance_criteria": "BRIEF"
  },
  "warnings": ["Missing solution section", "Brief acceptance criteria"]
}
"@ | Out-File -FilePath $originalReport -Encoding UTF8
    
    # Generate fixups
    python "skills\fixups.generate\scripts\generate.py"
    
    # Check if fixups were generated
    if (Test-Path "$FeatureDir\feature.fixups.md") {
        $fixupsContent = Get-Content "$FeatureDir\feature.fixups.md" -Raw
        if ($fixupsContent -match "Critical Issues" -and $fixupsContent -match "CRIT-") {
            Write-Host "✅ Fixup generation verified for RED PRD"
        } else {
            Write-Host "❌ Fixups not properly generated"
        }
        
        # Cleanup test fixups
        Remove-Item "$FeatureDir\feature.fixups.md" -ErrorAction SilentlyContinue
        Remove-Item "$FeatureDir\feature.quality.score.json" -ErrorAction SilentlyContinue
    }
    
    # Restore original report
    Move-Item $backupReport $originalReport -Force
    
} else {
    Write-Host "❌ Integration Test FAIL: Unexpected behavior with GREEN PRD"
    exit 1
}

Write-Host "✅ Fixups Generate skill migration complete!"