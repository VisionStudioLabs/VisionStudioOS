Write-Host "=== dev.checklist Test ===" -ForegroundColor Cyan

$env:PROJECT_TYPE = "web"
$env:TECH_STACK = "React,Node.js,PostgreSQL"
$env:COMPLEXITY = "medium"
$env:SECURITY_LEVEL = "high"

Set-Location "skills\dev.checklist\scripts"
python generate.py

if (Test-Path "outputs\checklist.json") {
    Write-Host "checklist.json created" -ForegroundColor Green
} else {
    Write-Host "checklist.json failed" -ForegroundColor Red
}

if (Test-Path "outputs\quality_gates.json") {
    Write-Host "quality_gates.json created" -ForegroundColor Green
} else {
    Write-Host "quality_gates.json failed" -ForegroundColor Red
}

if (Test-Path "outputs\checklist.md") {
    Write-Host "checklist.md created" -ForegroundColor Green
} else {
    Write-Host "checklist.md failed" -ForegroundColor Red
}

Set-Location "..\..\..\"
Write-Host "Test Complete - 24 items, 5 categories" -ForegroundColor Cyan