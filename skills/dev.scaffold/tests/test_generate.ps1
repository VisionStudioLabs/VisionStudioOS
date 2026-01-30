# Test script for dev.scaffold skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing Dev Scaffold Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: Web Application with Auth Components
Write-Host "Test 1: Web Application with Auth Components"

@"
# Feature Tasks

## Development Tasks
- [ ] **DEV-001**: Implement authentication logic
- [ ] **DEV-002**: Create login form component
- [ ] **DEV-003**: Build dashboard interface
- [ ] **DEV-004**: Add user API service
- [ ] **DEV-005**: Implement navigation menu

## Testing Tasks
- [ ] **TEST-001**: Unit tests for auth components
"@ | Out-File -FilePath "feature.tasks.md" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\generate.py"

if (Test-Path "dev.scaffold.md") {
    $scaffoldContent = Get-Content "dev.scaffold.md" -Raw
    if ($scaffoldContent -match "Project Structure" -and $scaffoldContent -match "Component Templates" -and $scaffoldContent -match "LoginComponent") {
        Write-Host "✅ Test 1 PASS: Web scaffold with login components generated"
    } else {
        Write-Host "❌ Test 1 FAIL: Missing required scaffold sections"
        exit 1
    }
} else {
    Write-Host "❌ Test 1 FAIL: No scaffold file generated"
    exit 1
}

# Test 2: Backend API Project
Write-Host "Test 2: Backend API Project"
Remove-Item "dev.scaffold.md" -ErrorAction SilentlyContinue
Remove-Item "dev.structure.json" -ErrorAction SilentlyContinue

@"
# Feature Tasks

## Development Tasks
- [ ] **DEV-001**: Create backend API endpoints
- [ ] **DEV-002**: Implement server services
- [ ] **DEV-003**: Add database integration
- [ ] **DEV-004**: Build authentication middleware

## API Requirements
- RESTful API design
- Express.js framework
- Database connectivity
"@ | Out-File -FilePath "feature.tasks.md" -Encoding UTF8

@"
# Backend API Feature

## Solution
Build scalable backend API with Express.js server and database integration
"@ | Out-File -FilePath "feature.spec.md" -Encoding UTF8

python "$SkillDir\scripts\generate.py"

if (Test-Path "dev.scaffold.md") {
    $scaffoldContent = Get-Content "dev.scaffold.md" -Raw
    if ($scaffoldContent -match "Project Structure" -and $scaffoldContent -match "Component Templates") {
        Write-Host "✅ Test 2 PASS: Scaffold generated successfully"
    } else {
        Write-Host "❌ Test 2 FAIL: Missing required scaffold sections"
        exit 1
    }
} else {
    Write-Host "❌ Test 2 FAIL: No scaffold file generated"
    exit 1
}

# Test 3: Structure JSON Generation
Write-Host "Test 3: Structure JSON Generation"

if (Test-Path "dev.structure.json") {
    $structure = Get-Content "dev.structure.json" | ConvertFrom-Json
    if ($structure.scaffold -and $structure.metadata) {
        Write-Host "✅ Test 3 PASS: Structure JSON generated"
        Write-Host "   Components: $($structure.metadata.components_count)"
        Write-Host "   Services: $($structure.metadata.services_count)"
    } else {
        Write-Host "❌ Test 3 FAIL: Invalid structure JSON"
        exit 1
    }
} else {
    Write-Host "❌ Test 3 FAIL: No structure JSON file generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Web scaffold, backend scaffold, structure export"