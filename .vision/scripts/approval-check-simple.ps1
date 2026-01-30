# Simple Approval Check (PowerShell)
param([string]$FeatureDir = $env:VISION_FEATURE_DIR)

Write-Host "Checking approval requirements..."

if (-not $FeatureDir) {
    Write-Host "No VISION_FEATURE_DIR set, skipping approval check"
    exit 0
}

if (-not (Test-Path $FeatureDir)) {
    Write-Host "Feature directory not found: $FeatureDir"
    exit 1
}

$featureName = Split-Path $FeatureDir -Leaf
Write-Host "Checking feature: $featureName"

# Check for high-risk indicators
$prdFile = Join-Path $FeatureDir "feature.spec.md"
$isHighRisk = $false

if (Test-Path $prdFile) {
    $content = Get-Content $prdFile -Raw
    if ($content -match "security|destructive|critical|high.*risk") {
        $isHighRisk = $true
    }
}

if ($isHighRisk) {
    Write-Host "High-risk feature detected, approval required"
    
    $approvalFile = Join-Path $FeatureDir "feature.approval.md"
    if (Test-Path $approvalFile) {
        $approvalContent = Get-Content $approvalFile -Raw
        if ($approvalContent -notmatch "APPROVER_NAME|APPROVAL_DATE|APPROVAL_ID") {
            Write-Host "Valid approval found"
            exit 0
        }
    }
    
    Write-Host "FAIL: High-risk feature requires approval"
    Write-Host "Required: $FeatureDir\feature.approval.md"
    Write-Host "Template: .vision\templates\feature\feature.approval.md"
    exit 1
} else {
    Write-Host "Low-risk feature, no approval required"
    exit 0
}