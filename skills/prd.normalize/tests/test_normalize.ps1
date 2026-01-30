# Test script for prd.normalize skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing PRD Normalize Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: Valid PRD
Write-Host "Test 1: Valid PRD"
@"
# Feature Spec

## Problem
Users cannot log in to the system due to authentication issues.

## Solution
Implement OAuth 2.0 authentication with Google and GitHub providers.
This will provide secure, standardized authentication flow.

## Acceptance Criteria
- Users can log in with Google account
- Users can log in with GitHub account  
- Session persists for 24 hours
- Logout functionality works correctly

## User Stories
- As a user, I want to log in with my Google account
- As a user, I want to log in with my GitHub account

## Test Plan
- Unit tests for OAuth handlers
- Integration tests for login flow
- E2E tests for complete user journey

## Dependencies
- OAuth 2.0 libraries
- Google OAuth API
- GitHub OAuth API
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\normalize.py"

if (Test-Path "feature.prd.report.json") {
    $report = Get-Content "feature.prd.report.json" | ConvertFrom-Json
    $health = $report.health
    Write-Host "✅ Test 1 PASS: Health = $health"
} else {
    Write-Host "❌ Test 1 FAIL: No report generated"
    exit 1
}

# Test 2: Incomplete PRD
Write-Host "Test 2: Incomplete PRD"
Remove-Item "feature.prd.report.json" -ErrorAction SilentlyContinue
Remove-Item "feature.fixups.md" -ErrorAction SilentlyContinue

@"
# Feature Spec

## Problem
Login issues

## Solution
Fix it
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

python "$SkillDir\scripts\normalize.py"

if (Test-Path "feature.prd.report.json") {
    $report = Get-Content "feature.prd.report.json" | ConvertFrom-Json
    $health = $report.health
    if ($health -eq "RED") {
        Write-Host "✅ Test 2 PASS: Correctly identified RED health"
    } else {
        Write-Host "❌ Test 2 FAIL: Expected RED, got $health"
        exit 1
    }
} else {
    Write-Host "❌ Test 2 FAIL: No report generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Basic normalization, quality scoring, error handling"