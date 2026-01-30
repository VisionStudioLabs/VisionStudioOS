Write-Host "=== orch.evaluate_quality Test ===" -ForegroundColor Cyan

$env:ARTIFACTS = "features/FEAT-0001-feature-pack-generator/prd.md,features/FEAT-0001-feature-pack-generator/tasks.json"
$env:THRESHOLD = "75"
$env:CONTEXT = "feature development"

Set-Location "skills\orch.evaluate_quality\scripts"
python generate.py

if (Test-Path "outputs\quality_report.json") {
    Write-Host "quality_report.json created" -ForegroundColor Green
} else {
    Write-Host "quality_report.json failed" -ForegroundColor Red
}

if (Test-Path "outputs\recommendations.md") {
    Write-Host "recommendations.md created" -ForegroundColor Green
} else {
    Write-Host "recommendations.md failed" -ForegroundColor Red
}

if (Test-Path "outputs\decision.json") {
    Write-Host "decision.json created" -ForegroundColor Green
} else {
    Write-Host "decision.json failed" -ForegroundColor Red
}

Set-Location "..\..\..\"
Write-Host "Test Complete - Quality evaluation done" -ForegroundColor Cyan