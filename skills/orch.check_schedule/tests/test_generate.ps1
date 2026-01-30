$env:COMPLETION = "71"
Set-Location "skills\orch.check_schedule\scripts"
python generate.py
Set-Location "..\..\..\"
Write-Host "orch.check_schedule test complete" -ForegroundColor Green