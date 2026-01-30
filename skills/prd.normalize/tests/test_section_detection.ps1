# Section Detection Test Suite
# Tests numbered headers, variations, edge cases

$ErrorActionPreference = "Stop"

$testDir = ".vision\tests\prd-normalize"
New-Item -ItemType Directory -Force -Path $testDir | Out-Null

function Test-Case {
    param($name, $content, $expectedScore)
    
    $featureDir = "$testDir\test-$name"
    New-Item -ItemType Directory -Force -Path $featureDir | Out-Null
    
    Set-Content "$featureDir\feature.spec.md" -Value $content -Encoding UTF8
    
    python skills\prd.normalize\scripts\normalize_v2.py $featureDir | Out-Null
    
    $report = Get-Content "$featureDir\feature.prd.report.json" | ConvertFrom-Json
    $actual = $report.score
    
    if ($actual -eq $expectedScore) {
        Write-Host "✅ $name : PASS (score=$actual)" -ForegroundColor Green
        return $true
    } else {
        Write-Host "❌ $name : FAIL (expected=$expectedScore, actual=$actual)" -ForegroundColor Red
        return $false
    }
}

Write-Host "`n🧪 Running 20 Section Detection Tests...`n"

$passed = 0
$total = 20

# Test 1-5: Numbered headers
$passed += Test-Case "numbered-1" "## 1. Title & One-liner`n## 2. Purpose`n## 3. Goals / Non-Goals`n## 4. Requirements`n## 8. Success Criteria" 100
$passed += Test-Case "numbered-2" "## 1) Title`n## 2) Purpose`n## 3) Goals`n## 4) Requirements`n## 5) Success Criteria" 100
$passed += Test-Case "numbered-3" "# 1. Title`n# 2. Purpose`n# 3. Goals`n# 4. Requirements`n# 5. Success Criteria" 100
$passed += Test-Case "mixed-levels" "## Title`n### 1. Purpose`n## Goals`n### Requirements`n## Success Criteria" 100
$passed += Test-Case "with-markers" "## Title [REQUIRED]`n## Purpose [REQUIRED]`n## Goals`n## Requirements`n## Success Criteria [REQUIRED]" 100

# Test 6-10: Variations
$passed += Test-Case "lowercase" "## title`n## purpose`n## goals`n## requirements`n## success criteria" 100
$passed += Test-Case "title-case" "## Title`n## Purpose`n## Goals`n## Requirements`n## Success Criteria" 100
$passed += Test-Case "with-colons" "## Title:`n## Purpose:`n## Goals:`n## Requirements:`n## Success Criteria:" 100
$passed += Test-Case "extra-spaces" "##  Title  `n##  Purpose  `n##  Goals  `n##  Requirements  `n##  Success Criteria  " 100
$passed += Test-Case "underscores" "## Title_And_More`n## Purpose_Section`n## Goals_List`n## Requirements_Doc`n## Success_Criteria_Items" 100

# Test 11-15: Partial matches
$passed += Test-Case "missing-one" "## Title`n## Purpose`n## Goals`n## Requirements" 80
$passed += Test-Case "missing-two" "## Title`n## Purpose`n## Goals" 60
$passed += Test-Case "missing-three" "## Title`n## Purpose" 40
$passed += Test-Case "only-title" "## Title" 20
$passed += Test-Case "empty-doc" "" 0

# Test 16-20: Edge cases
$passed += Test-Case "duplicate-headers" "## Title`n## Title`n## Purpose`n## Goals`n## Requirements`n## Success Criteria" 100
$passed += Test-Case "nested-numbers" "## 1.1 Title`n## 2.1 Purpose`n## 3.1 Goals`n## 4.1 Requirements`n## 5.1 Success Criteria" 100
$passed += Test-Case "long-numbers" "## 10. Title`n## 20. Purpose`n## 30. Goals`n## 40. Requirements`n## 50. Success Criteria" 100
$passed += Test-Case "mixed-formats" "# Title`n## 1. Purpose`n### Goals`n## 2) Requirements`n# Success Criteria" 100
$passed += Test-Case "with-content" "## Title`nSome content`n## Purpose`nMore content`n## Goals`n- Goal 1`n## Requirements`n1. Req 1`n## Success Criteria`n- [ ] Done" 100

Write-Host "`n📊 Results: $passed / $total tests passed`n"

if ($passed -eq $total) {
    Write-Host "✅ All tests PASSED!" -ForegroundColor Green
    exit 0
} else {
    Write-Host "❌ Some tests FAILED" -ForegroundColor Red
    exit 1
}
