# Test script for design.tokens skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing Design Tokens Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: Authentication Context
Write-Host "Test 1: Authentication Context"

@"
# Authentication Feature

## Problem
Users need secure login system with modern UI

## Solution
Implement OAuth-based authentication with:
- Login form with email/password
- Social login buttons
- Security indicators
- Error handling

## Acceptance Criteria
- Users can log in with email/password
- Social login works (Google, GitHub)
- Form validation provides clear feedback
- Security best practices followed
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\generate.py"

if (Test-Path "design.tokens.md") {
    $tokensContent = Get-Content "design.tokens.md" -Raw
    if ($tokensContent -match "Colors" -and $tokensContent -match "Typography" -and $tokensContent -match "Authentication") {
        Write-Host "✅ Test 1 PASS: Authentication tokens generated"
    } else {
        Write-Host "❌ Test 1 FAIL: Missing required token sections"
        exit 1
    }
} else {
    Write-Host "❌ Test 1 FAIL: No tokens file generated"
    exit 1
}

# Test 2: Dashboard Context with Tasks
Write-Host "Test 2: Dashboard Context with Tasks"
Remove-Item "design.tokens.md" -ErrorAction SilentlyContinue
Remove-Item "design.system.json" -ErrorAction SilentlyContinue

@"
# Analytics Dashboard

## Problem
Users need comprehensive analytics dashboard

## Solution
Create interactive dashboard with charts, tables, and filters
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

@"
# Feature Tasks

## Development Tasks
- [ ] **DEV-001**: Implement chart components
- [ ] **DEV-002**: Create data table
- [ ] **DEV-003**: Add filter controls
- [ ] **DEV-004**: Build navigation menu
"@ | Out-File -FilePath "feature.tasks.md" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

if (Test-Path "design.tokens.md") {
    $tokensContent = Get-Content "design.tokens.md" -Raw
    if ($tokensContent -match "Dashboard" -and $tokensContent -match "Shadows") {
        Write-Host "✅ Test 2 PASS: Dashboard tokens with shadows generated"
    } else {
        Write-Host "❌ Test 2 FAIL: Dashboard context not properly detected"
        exit 1
    }
} else {
    Write-Host "❌ Test 2 FAIL: No tokens file generated"
    exit 1
}

# Test 3: System JSON Generation
Write-Host "Test 3: System JSON Generation"

if (Test-Path "design.system.json") {
    $system = Get-Content "design.system.json" | ConvertFrom-Json
    if ($system.tokens -and $system.metadata) {
        Write-Host "✅ Test 3 PASS: System JSON generated"
    } else {
        Write-Host "❌ Test 3 FAIL: Invalid system JSON structure"
        exit 1
    }
} else {
    Write-Host "❌ Test 3 FAIL: No system JSON file generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Context detection, token generation, system export"