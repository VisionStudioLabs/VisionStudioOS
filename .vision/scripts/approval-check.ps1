# Approval Check Script (PowerShell)
# Ensures high-risk features have proper approval before execution

param(
    [string]$FeatureDir = $env:VISION_FEATURE_DIR
)

function Test-ApprovalRequired {
    param([string]$FeatureDir)
    
    $featureName = Split-Path $FeatureDir -Leaf
    $prdFile = Join-Path $FeatureDir "feature.spec.md"
    
    # Check if feature has high/critical risk indicators
    if (Test-Path $prdFile) {
        $content = Get-Content $prdFile -Raw
        if ($content -match "high.*risk|critical.*risk|security.*impact|destructive") {
            return $true  # Approval required
        }
    }
    
    # Check policy.yaml for risk level
    $policyFile = ".vision\execution\policy.yaml"
    if (Test-Path $policyFile) {
        $policyContent = Get-Content $policyFile -Raw
        if ($policyContent -match "high|critical") {
            return $true  # Approval required for high/critical
        }
    }
    
    return $false  # No approval required
}

function Test-ApprovalExists {
    param([string]$FeatureDir)
    
    $approvalFile = Join-Path $FeatureDir "feature.approval.md"
    
    if (-not (Test-Path $approvalFile)) {
        return $false  # No approval file
    }
    
    # Check if approval is properly filled out
    $content = Get-Content $approvalFile -Raw
    if ($content -match "\{APPROVER_NAME\}|\{APPROVAL_DATE\}|\{APPROVAL_ID\}") {
        return $false  # Template not filled
    }
    
    # Check if approval is not expired
    if ($content -match "Valid Until: `([^`]+)`") {
        $expiryDate = $matches[1]
        $currentDate = Get-Date -Format 'yyyy-MM-dd'
        if ($currentDate -gt $expiryDate) {
            return $false  # Expired approval
        }
    }
    
    return $true  # Valid approval exists
}

# Main execution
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

if (Test-ApprovalRequired $FeatureDir) {
    Write-Host "High-risk feature detected, approval required"
    
    if (Test-ApprovalExists $FeatureDir) {
        Write-Host "Valid approval found"
        exit 0
    } else {
        Write-Host "FAIL: High-risk feature requires approval"
        Write-Host ""
        Write-Host "Required: $FeatureDir\feature.approval.md"
        Write-Host "Template: .vision\templates\feature\feature.approval.md"
        Write-Host ""
        Write-Host "Action: Get approval from authorized approver before proceeding"
        exit 1
    }
} else {
    Write-Host "Low-risk feature, no approval required"
    exit 0
}