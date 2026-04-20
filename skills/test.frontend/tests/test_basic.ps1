#!/usr/bin/env pwsh
# Test: test.frontend skill

$ErrorActionPreference = "Stop"

Write-Host "Testing test.frontend skill..." -ForegroundColor Cyan

$scriptPath = "$PSScriptRoot\..\scripts\run.py"
if (-not (Test-Path $scriptPath)) {
    Write-Host "[FAIL] run.py not found" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] Script exists" -ForegroundColor Green

Write-Host "`n[SUCCESS] All tests passed" -ForegroundColor Green
exit 0
