# Test script for design.map skill (PowerShell)

$SkillDir = Split-Path $PSScriptRoot -Parent
$TestDir = Join-Path $SkillDir "tests"
$TempDir = Join-Path $TestDir "temp"

Write-Host "Testing Design Map Skill..."

# Setup
if (Test-Path $TempDir) { Remove-Item $TempDir -Recurse -Force }
New-Item -ItemType Directory -Path $TempDir -Force | Out-Null
Set-Location $TempDir

# Test 1: Basic Design Map Generation
Write-Host "Test 1: Basic Design Map Generation"

@"
# Design Tokens

## Colors
- **Primary**: `#007bff`
- **Secondary**: `#6c757d`
- **Success**: `#28a745`

## Typography
- **H1**: 24px
- **Body**: 16px
- **Caption**: 14px

## Spacing
- **SM**: 8px
- **MD**: 16px
- **LG**: 24px
"@ | Out-File -FilePath "design.tokens.md" -Encoding UTF8

@"
# Dev Scaffold

## Component Templates
### LoginComponent
- Type: functional
- Props: user, onLogin

### DashboardComponent  
- Type: functional
- Props: data, filters
"@ | Out-File -FilePath "dev.scaffold.md" -Encoding UTF8

$env:VISION_FEATURE_DIR = $TempDir
python "$SkillDir\scripts\generate.py"

if (Test-Path "design.map.md") {
    $mapContent = Get-Content "design.map.md" -Raw
    if ($mapContent -match "Component-Token Mapping" -and $mapContent -match "User Flow" -and $mapContent -match "LoginComponent") {
        Write-Host "✅ Test 1 PASS: Design map generated with mappings"
    } else {
        Write-Host "❌ Test 1 FAIL: Missing required map sections"
        exit 1
    }
} else {
    Write-Host "❌ Test 1 FAIL: No design map file generated"
    exit 1
}

# Test 2: Flow JSON Generation
Write-Host "Test 2: Flow JSON Generation"

if (Test-Path "design.flow.json") {
    $flow = Get-Content "design.flow.json" | ConvertFrom-Json
    if ($flow.user_flow -and $flow.component_mappings) {
        Write-Host "✅ Test 2 PASS: Flow JSON generated"
    } else {
        Write-Host "❌ Test 2 FAIL: Invalid flow JSON structure"
        exit 1
    }
} else {
    Write-Host "❌ Test 2 FAIL: No flow JSON file generated"
    exit 1
}

# Cleanup
Set-Location $SkillDir
Remove-Item $TempDir -Recurse -Force

Write-Host "✅ All tests passed!"
Write-Host "Coverage: Component mapping, user flow, JSON export"