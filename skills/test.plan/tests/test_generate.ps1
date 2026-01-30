# Test script for test.plan skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing Test Plan Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: Basic Feature with Acceptance Criteria
Write-Host "Test 1: Basic Feature with Acceptance Criteria"

@"
# User Authentication Feature

## Problem
Users need secure access to the system

## Solution
Implement OAuth-based authentication system

## Acceptance Criteria
- Users can log in with email and password
- Users can log in with social accounts (Google, GitHub)
- Invalid credentials show appropriate error messages
- Sessions persist for 24 hours
- Users can log out and invalidate sessions

## User Stories
- As a user, I want to log in with my email so that I can access my account
- As a user, I want to use social login so that I don't need to remember another password
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\generate.py"

if (Test-Path "test.plan.md") {
    $planContent = Get-Content "test.plan.md" -Raw
    if ($planContent -match "Unit Tests" -and $planContent -match "Integration Tests" -and $planContent -match "UI Tests") {
        Write-Host "✅ Test 1 PASS: Test plan generated with required categories"
    } else {
        Write-Host "❌ Test 1 FAIL: Missing required test categories"
        exit 1
    }
} else {
    Write-Host "❌ Test 1 FAIL: No test plan file generated"
    exit 1
}

# Test 2: Feature with Security and Performance Aspects
Write-Host "Test 2: Feature with Security and Performance Aspects"
Remove-Item "test.plan.md" -ErrorAction SilentlyContinue
Remove-Item "test.cases.json" -ErrorAction SilentlyContinue

@"
# High-Performance Dashboard

## Problem
Users need fast, secure analytics dashboard

## Solution
Build scalable dashboard with security controls and performance optimization

## Acceptance Criteria
- Dashboard loads in under 2 seconds
- Supports 1000+ concurrent users
- Role-based access control enforced
- Data encryption in transit and at rest

## Security Requirements
- Authentication required for all access
- Authorization based on user roles
- Input validation prevents injection attacks
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

if (Test-Path "test.plan.md") {
    $planContent = Get-Content "test.plan.md" -Raw
    if ($planContent -match "Security Tests" -and $planContent -match "Performance Tests") {
        Write-Host "✅ Test 2 PASS: Security and performance tests generated"
    } else {
        Write-Host "❌ Test 2 FAIL: Missing security or performance tests"
        exit 1
    }
} else {
    Write-Host "❌ Test 2 FAIL: No test plan file generated"
    exit 1
}

# Test 3: Test Cases JSON Generation
Write-Host "Test 3: Test Cases JSON Generation"

if (Test-Path "test.cases.json") {
    $cases = Get-Content "test.cases.json" | ConvertFrom-Json
    if ($cases.test_cases -and $cases.metadata) {
        Write-Host "✅ Test 3 PASS: Test cases JSON generated"
        Write-Host "   Total cases: $($cases.metadata.total_cases)"
        Write-Host "   Categories: $($cases.metadata.categories.Count)"
    } else {
        Write-Host "❌ Test 3 FAIL: Invalid test cases JSON structure"
        exit 1
    }
} else {
    Write-Host "❌ Test 3 FAIL: No test cases JSON file generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Basic test plan, security/performance tests, JSON export"