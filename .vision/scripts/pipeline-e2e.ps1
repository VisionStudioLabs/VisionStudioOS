# E2E Pipeline Integration Script (PowerShell)
# Chains all 6 migrated skills: PRD → Tasks → Fixups → Design → Dev → Test

param(
    [string]$FeatureDir = $env:VISION_FEATURE_DIR
)

if (-not $FeatureDir) {
    Write-Host "Error: VISION_FEATURE_DIR not set" -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $FeatureDir)) {
    Write-Host "Error: Feature directory not found: $FeatureDir" -ForegroundColor Red
    exit 1
}

$FeatureName = Split-Path $FeatureDir -Leaf
Write-Host "🚀 Starting E2E Pipeline for: $FeatureName" -ForegroundColor Green
Write-Host "Feature Directory: $FeatureDir"

# Performance tracking
$StartTime = Get-Date

# Step 1: PRD Normalize
Write-Host ""
Write-Host "📋 Step 1/6: PRD Normalize" -ForegroundColor Cyan
$env:VISION_FEATURE_DIR = $FeatureDir
python "skills\prd.normalize\scripts\normalize.py"

# Check PRD health before proceeding
$ReportFile = Join-Path $FeatureDir "feature.prd.report.json"
if (Test-Path $ReportFile) {
    $report = Get-Content $ReportFile | ConvertFrom-Json
    $health = $report.health
    Write-Host "PRD Health: $health"
    
    if ($health -eq "RED") {
        Write-Host "⚠️  PRD health is RED - generating fixups" -ForegroundColor Yellow
        python "skills\fixups.generate\scripts\generate.py"
        Write-Host "❌ Pipeline stopped: Please address fixups in feature.fixups.md" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "❌ PRD normalization failed" -ForegroundColor Red
    exit 1
}

# Step 2: Tasks Generate
Write-Host ""
Write-Host "📝 Step 2/6: Tasks Generate" -ForegroundColor Cyan
python "skills\tasks.generate\scripts\generate.py"

# Step 3: Design Tokens
Write-Host ""
Write-Host "🎨 Step 3/6: Design Tokens" -ForegroundColor Cyan
python "skills\design.tokens\scripts\generate.py"

# Step 4: Dev Scaffold
Write-Host ""
Write-Host "⚙️  Step 4/6: Dev Scaffold" -ForegroundColor Cyan
python "skills\dev.scaffold\scripts\generate.py"

# Step 5: Test Plan
Write-Host ""
Write-Host "🧪 Step 5/6: Test Plan" -ForegroundColor Cyan
python "skills\test.plan\scripts\generate.py"

# Step 6: Fixups Generate (final check)
Write-Host ""
Write-Host "🔧 Step 6/6: Final Fixups Check" -ForegroundColor Cyan
python "skills\fixups.generate\scripts\generate.py"

# Performance calculation
$EndTime = Get-Date
$Duration = ($EndTime - $StartTime).TotalSeconds

Write-Host ""
Write-Host "✅ E2E Pipeline Complete!" -ForegroundColor Green
Write-Host "⏱️  Total Duration: $([math]::Round($Duration, 1))s"
Write-Host ""
Write-Host "📊 Generated Artifacts:"
Write-Host "  - feature.prd.report.json (PRD analysis)"
Write-Host "  - feature.tasks.md (Development tasks)"
Write-Host "  - feature.dependencies.json (Task dependencies)"
Write-Host "  - design.tokens.md (Design system)"
Write-Host "  - design.system.json (Structured tokens)"
Write-Host "  - dev.scaffold.md (Development guide)"
Write-Host "  - dev.structure.json (Project structure)"
Write-Host "  - test.plan.md (Test strategy)"
Write-Host "  - test.cases.json (Test cases)"

# Check if all artifacts exist
$Artifacts = @(
    "feature.prd.report.json",
    "feature.tasks.md",
    "feature.dependencies.json",
    "design.tokens.md",
    "design.system.json",
    "dev.scaffold.md",
    "dev.structure.json",
    "test.plan.md",
    "test.cases.json"
)

$MissingCount = 0
foreach ($artifact in $Artifacts) {
    $artifactPath = Join-Path $FeatureDir $artifact
    if (-not (Test-Path $artifactPath)) {
        Write-Host "⚠️  Missing: $artifact" -ForegroundColor Yellow
        $MissingCount++
    }
}

if ($MissingCount -eq 0) {
    Write-Host "🎉 All artifacts generated successfully!" -ForegroundColor Green
    
    # Performance target check
    if ($Duration -le 30) {
        Write-Host "🚀 Performance target achieved: $([math]::Round($Duration, 1))s ≤ 30s" -ForegroundColor Green
    } else {
        Write-Host "⏰ Performance target missed: $([math]::Round($Duration, 1))s > 30s" -ForegroundColor Yellow
    }
} else {
    Write-Host "❌ Pipeline incomplete: $MissingCount artifacts missing" -ForegroundColor Red
    exit 1
}