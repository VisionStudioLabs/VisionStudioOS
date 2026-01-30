$env:COMPONENTS = "10"
$env:ISSUES = "2"
Set-Location "skills\orch.collect_status\scripts"
python generate.py
Set-Location "..\..\..\"
Write-Host "orch.collect_status test complete" -ForegroundColor Green