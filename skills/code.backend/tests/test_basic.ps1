#!/usr/bin/env pwsh
# Test: code.backend skill

$ErrorActionPreference = "Stop"

Write-Host "Testing code.backend skill..." -ForegroundColor Cyan

# Test 1: Script exists
$scriptPath = "$PSScriptRoot\..\scripts\generate.py"
if (-not (Test-Path $scriptPath)) {
    Write-Host "[FAIL] generate.py not found" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] Script exists" -ForegroundColor Green

# Test 2: Templates exist
$templatePath = "$PSScriptRoot\..\templates"
if (-not (Test-Path $templatePath)) {
    Write-Host "[FAIL] Templates directory not found" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] Templates exist" -ForegroundColor Green

Write-Host "`n[SUCCESS] All tests passed" -ForegroundColor Green
exit 0
