# Hybrid Vision OS - PowerShell Wrapper
# Usage: vision-auto.ps1 <feature_dir> [-Mode <mode>]

param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$FeatureDir,
    
    [Parameter(Mandatory=$false)]
    [ValidateSet("safe", "balanced", "turbo", "full-auto")]
    [string]$Mode = "balanced",
    
    [switch]$Help
)

if ($Help) {
    Write-Host "Hybrid Vision OS - Autonomous Execution"
    Write-Host ""
    Write-Host "Usage: .\vision-auto.ps1 <feature_dir> [-Mode <mode>]"
    Write-Host ""
    Write-Host "Modes:"
    Write-Host "  safe      - 4 approvals, 7 minutes (new users)"
    Write-Host "  balanced  - 2-3 approvals, 5 minutes (default)"
    Write-Host "  turbo     - 0-1 approvals, 3 minutes (experienced)"
    Write-Host "  full-auto - 0 approvals, 3 minutes (CI/CD)"
    Write-Host ""
    Write-Host "Examples:"
    Write-Host "  .\vision-auto.ps1 features\FEAT-0001"
    Write-Host "  .\vision-auto.ps1 features\FEAT-0001 -Mode turbo"
    Write-Host "  .\vision-auto.ps1 . -Mode safe"
    exit 0
}

# Get script directory
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent (Split-Path -Parent $ScriptDir)
$ScriptsDir = Join-Path $RootDir ".vision\scripts"

# Validate feature directory
if (-not (Test-Path $FeatureDir)) {
    Write-Host "Error: Feature directory not found: $FeatureDir" -ForegroundColor Red
    exit 1
}

# Convert to absolute path
$FeatureDir = Resolve-Path $FeatureDir

Write-Host "🤖 Starting Hybrid Vision OS" -ForegroundColor Cyan
Write-Host "Feature: $(Split-Path -Leaf $FeatureDir)" -ForegroundColor White
Write-Host "Mode: $Mode" -ForegroundColor White
Write-Host ""

# Execute hybrid orchestrator
$HybridScript = Join-Path $ScriptsDir "hybrid-orchestrator.py"
python $HybridScript $FeatureDir $Mode

exit $LASTEXITCODE