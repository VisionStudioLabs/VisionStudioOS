#!/usr/bin/env pwsh
# Test: design.trend-learning skill

$ErrorActionPreference = "Stop"

Write-Host "Testing design.trend-learning skill..." -ForegroundColor Cyan

$scriptPath = "$PSScriptRoot\..\scripts"
if (-not (Test-Path $scriptPath)) {
    Write-Host "[FAIL] scripts directory not found" -ForegroundColor Red
    exit 1
}
Write-Host "[PASS] Scripts directory exists" -ForegroundColor Green

Write-Host "`n[SUCCESS] All tests passed" -ForegroundColor Green
exit 0
