#!/usr/bin/env pwsh
# Test: test.performance skill

$ErrorActionPreference = "Stop"

Write-Host "Testing test.performance skill..." -ForegroundColor Cyan

$scriptPath = "$PSScriptRoot\..\scripts\run.py"
if (-not (Test-Path $scriptPath)) {
    Write-Host "[FAIL] run.py not found" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] Script exists" -ForegroundColor Green

Write-Host "`n[SUCCESS] All tests passed" -ForegroundColor Green
exit 0
