#!/usr/bin/env powershell
# System Integration Test - Full Vision OS Validation

Write-Host "=== Vision OS System Integration Test ===" -ForegroundColor Cyan

# Test 1: E2E Pipeline Performance
Write-Host "Testing E2E Pipeline Performance..." -ForegroundColor Yellow
$startTime = Get-Date
& ".\.vision\scripts\pipeline-e2e.ps1"
$endTime = Get-Date
$duration = ($endTime - $startTime).TotalSeconds

if ($duration -lt 20) {
    Write-Host "✅ E2E Performance: ${duration}s (Target: <20s)" -ForegroundColor Green
} else {
    Write-Host "❌ E2E Performance: ${duration}s (Exceeds 20s target)" -ForegroundColor Red
}

# Test 2: All Skills Validation
Write-Host "Validating All 14 Skills..." -ForegroundColor Yellow
$skillDirs = Get-ChildItem "skills" -Directory
$passedSkills = 0

foreach ($skill in $skillDirs) {
    $testScript = "skills\$($skill.Name)\tests\test_generate.ps1"
    if (Test-Path $testScript) {
        try {
            & powershell -ExecutionPolicy Bypass -File $testScript -ErrorAction Stop
            $passedSkills++
            Write-Host "  ✅ $($skill.Name)" -ForegroundColor Green
        } catch {
            Write-Host "  ❌ $($skill.Name)" -ForegroundColor Red
        }
    }
}

$skillPassRate = ($passedSkills / $skillDirs.Count) * 100
Write-Host "Skills Pass Rate: ${skillPassRate}% ($passedSkills/$($skillDirs.Count))" -ForegroundColor $(if ($skillPassRate -ge 95) { "Green" } else { "Red" })

# Test 3: Gate System Validation
Write-Host "Testing Gate System..." -ForegroundColor Yellow
if (Test-Path "vision-gate.sh") {
    Write-Host "✅ Gate system available" -ForegroundColor Green
} else {
    Write-Host "❌ Gate system missing" -ForegroundColor Red
}

# Test 4: Documentation Completeness
Write-Host "Checking Documentation..." -ForegroundColor Yellow
$requiredDocs = @(
    "docs\architecture.master.md",
    "docs\contracts\execution.contract.md",
    "docs\roles\completion-report.md"
)

$docScore = 0
foreach ($doc in $requiredDocs) {
    if (Test-Path $doc) {
        $docScore++
        Write-Host "  ✅ $doc" -ForegroundColor Green
    } else {
        Write-Host "  ❌ $doc" -ForegroundColor Red
    }
}

$docCompleteness = ($docScore / $requiredDocs.Count) * 100

# Final Report
Write-Host "`n=== Integration Test Results ===" -ForegroundColor Cyan
Write-Host "E2E Performance: ${duration}s (Target: <20s)" -ForegroundColor $(if ($duration -lt 20) { "Green" } else { "Red" })
Write-Host "Skills Pass Rate: ${skillPassRate}% (Target: >95%)" -ForegroundColor $(if ($skillPassRate -ge 95) { "Green" } else { "Red" })
Write-Host "Documentation: ${docCompleteness}% (Target: 100%)" -ForegroundColor $(if ($docCompleteness -eq 100) { "Green" } else { "Red" })

$overallPass = ($duration -lt 20) -and ($skillPassRate -ge 95) -and ($docCompleteness -eq 100)
Write-Host "Overall Status: $(if ($overallPass) { "✅ PASS" } else { "❌ FAIL" })" -ForegroundColor $(if ($overallPass) { "Green" } else { "Red" })

Write-Host "=== Integration Test Complete ===" -ForegroundColor Cyan