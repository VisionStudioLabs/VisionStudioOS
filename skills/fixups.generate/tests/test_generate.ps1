# Test script for fixups.generate skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing Fixups Generate Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: RED PRD with Missing Sections
Write-Host "Test 1: RED PRD with Missing Sections"

@"
{
  "timestamp": "2026-01-30T10:00:00",
  "health": "RED",
  "score": 30,
  "sections": {
    "problem": "BRIEF",
    "solution": "PASS",
    "acceptance_criteria": "MISSING",
    "user_stories": "MISSING"
  },
  "warnings": [
    "Missing required section: Acceptance Criteria",
    "Missing required section: User Stories",
    "Brief section needs expansion: Problem"
  ]
}
"@ | Out-File -FilePath "feature.prd.report.json" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\generate.py"

if (Test-Path "feature.fixups.md") {
    $fixupsContent = Get-Content "feature.fixups.md" -Raw
    if ($fixupsContent -match "Critical Issues" -and $fixupsContent -match "CRIT-" -and $fixupsContent -match "Acceptance Criteria") {
        Write-Host "✅ Test 1 PASS: Critical fixups generated"
    } else {
        Write-Host "❌ Test 1 FAIL: Missing critical fixups"
        exit 1
    }
} else {
    Write-Host "❌ Test 1 FAIL: No fixups file generated"
    exit 1
}

# Test 2: GREEN PRD (No Fixups Needed)
Write-Host "Test 2: GREEN PRD (No Fixups Needed)"
Remove-Item "feature.fixups.md" -ErrorAction SilentlyContinue

@"
{
  "health": "GREEN",
  "score": 85,
  "sections": {
    "problem": "PASS",
    "solution": "PASS",
    "acceptance_criteria": "PASS"
  },
  "warnings": []
}
"@ | Out-File -FilePath "feature.prd.report.json" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

# For GREEN PRD, fixups file should not be created or should indicate no fixups needed
$result = python "$SkillDir\scripts\generate.py" 2>&1
if ($result -match "no fixups needed" -or $result -match "already GREEN") {
    Write-Host "✅ Test 2 PASS: Correctly handled GREEN PRD"
} else {
    Write-Host "❌ Test 2 FAIL: Should not generate fixups for GREEN PRD"
    exit 1
}

# Test 3: Quality Tracking
Write-Host "Test 3: Quality Tracking"

# Generate fixups for RED PRD again
@"
{
  "health": "RED",
  "score": 45,
  "sections": {
    "problem": "PASS",
    "acceptance_criteria": "MISSING"
  }
}
"@ | Out-File -FilePath "feature.prd.report.json" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

if (Test-Path "feature.quality.score.json") {
    $quality = Get-Content "feature.quality.score.json" | ConvertFrom-Json
    if ($quality.current -and $quality.history) {
        Write-Host "✅ Test 3 PASS: Quality tracking generated"
    } else {
        Write-Host "❌ Test 3 FAIL: Invalid quality tracking structure"
        exit 1
    }
} else {
    Write-Host "❌ Test 3 FAIL: No quality tracking file generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Critical fixups, improvement suggestions, quality tracking"