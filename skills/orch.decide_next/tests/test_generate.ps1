Write-Host "=== orch.decide_next Test ===" -ForegroundColor Cyan

$env:CURRENT_STATE = "prd_complete"
$env:AVAILABLE_SKILLS = "gen.tasks,design.tokens,dev.scaffold"
$env:QUALITY_SCORE = "85"
$env:TIME_LIMIT = "300"

Set-Location "skills\orch.decide_next\scripts"
python generate.py

if (Test-Path "outputs\next_action.json") {
    Write-Host "next_action.json created" -ForegroundColor Green
} else {
    Write-Host "next_action.json failed" -ForegroundColor Red
}

if (Test-Path "outputs\workflow_plan.md") {
    Write-Host "workflow_plan.md created" -ForegroundColor Green
} else {
    Write-Host "workflow_plan.md failed" -ForegroundColor Red
}

if (Test-Path "outputs\priority_matrix.json") {
    Write-Host "priority_matrix.json created" -ForegroundColor Green
} else {
    Write-Host "priority_matrix.json failed" -ForegroundColor Red
}

Set-Location "..\..\..\"
Write-Host "Test Complete - Decision logic executed" -ForegroundColor Cyan