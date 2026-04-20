#!/usr/bin/env pwsh
# Test: dev.scaffold.advanced skill

$ErrorActionPreference = "Stop"

Write-Host "Testing dev.scaffold.advanced skill..." -ForegroundColor Cyan

$scriptPath = "$PSScriptRoot\..\scripts\generate.py"
if (-not (Test-Path $scriptPath)) {
    Write-Host "[FAIL] generate.py not found" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] Script exists" -ForegroundColor Green

Write-Host "`n[SUCCESS] All tests passed" -ForegroundColor Green
exit 0
