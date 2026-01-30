# Test script for tasks.generate skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing Tasks Generate Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: Valid PRD Report
Write-Host "Test 1: Valid PRD Report"

# Create mock PRD report
@"
{
  "timestamp": "2026-01-30T10:00:00",
  "health": "GREEN",
  "score": 85,
  "sections": {
    "problem": "PASS",
    "solution": "PASS",
    "acceptance_criteria": "PASS",
    "test_plan": "PASS"
  },
  "warnings": []
}
"@ | Out-File -FilePath "feature.prd.report.json" -Encoding UTF8

# Create mock PRD content
@"
# Feature Spec

## Problem
Users need better authentication

## Solution
- Implement OAuth 2.0 authentication
- Add multi-factor authentication
- Create user session management

## Acceptance Criteria
- Users can log in with OAuth
- MFA is enforced for admin users
- Sessions expire after 24 hours
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\generate.py"

if (Test-Path "feature.tasks.md") {
    $tasksContent = Get-Content "feature.tasks.md" -Raw
    if ($tasksContent -match "PLAN-001" -and $tasksContent -match "DEV-" -and $tasksContent -match "TEST-") {
        Write-Host "✅ Test 1 PASS: Tasks generated with proper structure"
    } else {
        Write-Host "❌ Test 1 FAIL: Tasks missing required structure"
        exit 1
    }
} else {
    Write-Host "❌ Test 1 FAIL: No tasks file generated"
    exit 1
}

# Test 2: RED PRD Health
Write-Host "Test 2: RED PRD Health"
Remove-Item "feature.tasks.md" -ErrorAction SilentlyContinue

@"
{
  "health": "RED",
  "score": 30,
  "sections": {
    "problem": "MISSING"
  }
}
"@ | Out-File -FilePath "feature.prd.report.json" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

if (-not (Test-Path "feature.tasks.md")) {
    Write-Host "✅ Test 2 PASS: Correctly blocked RED PRD"
} else {
    Write-Host "❌ Test 2 FAIL: Should not generate tasks for RED PRD"
    exit 1
}

# Test 3: Dependencies Generation
Write-Host "Test 3: Dependencies Generation"

# Restore GREEN PRD
@"
{
  "health": "GREEN",
  "score": 85,
  "sections": {
    "problem": "PASS",
    "solution": "PASS"
  }
}
"@ | Out-File -FilePath "feature.prd.report.json" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

if (Test-Path "feature.dependencies.json") {
    $deps = Get-Content "feature.dependencies.json" | ConvertFrom-Json
    if ($deps.nodes -and $deps.edges) {
        Write-Host "✅ Test 3 PASS: Dependencies generated"
    } else {
        Write-Host "❌ Test 3 FAIL: Invalid dependencies structure"
        exit 1
    }
} else {
    Write-Host "❌ Test 3 FAIL: No dependencies file generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Task generation, PRD validation, dependencies"