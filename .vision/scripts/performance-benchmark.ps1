# Performance Benchmark Script
# Measures E2E pipeline performance and tracks metrics

param(
    [string]$FeatureDir = $env:VISION_FEATURE_DIR,
    [int]$Iterations = 3
)

if (-not $FeatureDir) {
    Write-Host "Error: VISION_FEATURE_DIR not set" -ForegroundColor Red
    exit 1
}

$BenchmarkResults = @()
$FeatureName = Split-Path $FeatureDir -Leaf

Write-Host "🏃 Running Performance Benchmark for: $FeatureName" -ForegroundColor Green
Write-Host "Iterations: $Iterations"
Write-Host ""

for ($i = 1; $i -le $Iterations; $i++) {
    Write-Host "Run $i/$Iterations..." -ForegroundColor Cyan
    
    # Clean up previous artifacts (except original PRD)
    $artifactsToClean = @(
        "feature.prd.report.json",
        "feature.tasks.md", 
        "feature.dependencies.json",
        "design.tokens.md",
        "design.system.json",
        "dev.scaffold.md",
        "dev.structure.json",
        "test.plan.md",
        "test.cases.json",
        "feature.fixups.md",
        "feature.quality.score.json"
    )
    
    foreach ($artifact in $artifactsToClean) {
        $path = Join-Path $FeatureDir $artifact
        if (Test-Path $path) {
            Remove-Item $path -Force
        }
    }
    
    # Run E2E pipeline and measure time
    $startTime = Get-Date
    $result = powershell -ExecutionPolicy Bypass -File ".vision\scripts\pipeline-e2e.ps1" -FeatureDir $FeatureDir 2>&1
    $endTime = Get-Date
    
    $duration = ($endTime - $startTime).TotalSeconds
    $success = $LASTEXITCODE -eq 0
    
    $BenchmarkResults += [PSCustomObject]@{
        Run = $i
        Duration = [math]::Round($duration, 2)
        Success = $success
        Timestamp = $startTime.ToString("yyyy-MM-dd HH:mm:ss")
    }
    
    Write-Host "  Duration: $([math]::Round($duration, 2))s, Success: $success"
}

Write-Host ""
Write-Host "📊 Benchmark Results:" -ForegroundColor Green

# Calculate statistics
$successfulRuns = $BenchmarkResults | Where-Object { $_.Success }
$avgDuration = ($successfulRuns | Measure-Object -Property Duration -Average).Average
$minDuration = ($successfulRuns | Measure-Object -Property Duration -Minimum).Minimum
$maxDuration = ($successfulRuns | Measure-Object -Property Duration -Maximum).Maximum

Write-Host "  Average Duration: $([math]::Round($avgDuration, 2))s"
Write-Host "  Min Duration: $([math]::Round($minDuration, 2))s"
Write-Host "  Max Duration: $([math]::Round($maxDuration, 2))s"
Write-Host "  Success Rate: $($successfulRuns.Count)/$($BenchmarkResults.Count) ($([math]::Round(($successfulRuns.Count / $BenchmarkResults.Count) * 100, 1))%)"

# Performance assessment
if ($avgDuration -le 30) {
    Write-Host "🚀 Performance: EXCELLENT (≤30s target)" -ForegroundColor Green
} elseif ($avgDuration -le 45) {
    Write-Host "✅ Performance: GOOD (≤45s baseline)" -ForegroundColor Yellow
} else {
    Write-Host "⚠️  Performance: NEEDS IMPROVEMENT (>45s)" -ForegroundColor Red
}

# Save benchmark data
$benchmarkData = @{
    feature = $FeatureName
    timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    iterations = $Iterations
    results = $BenchmarkResults
    statistics = @{
        average_duration = [math]::Round($avgDuration, 2)
        min_duration = [math]::Round($minDuration, 2)
        max_duration = [math]::Round($maxDuration, 2)
        success_rate = [math]::Round(($successfulRuns.Count / $BenchmarkResults.Count) * 100, 1)
    }
}

$benchmarkFile = Join-Path $FeatureDir "performance.benchmark.json"
$benchmarkData | ConvertTo-Json -Depth 3 | Out-File $benchmarkFile -Encoding UTF8

Write-Host ""
Write-Host "💾 Benchmark data saved to: performance.benchmark.json"