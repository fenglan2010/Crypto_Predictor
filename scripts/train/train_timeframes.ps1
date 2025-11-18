# Interactive timeframe selection for training
$repoRoot = Join-Path $PSScriptRoot '..\..'
$activate = Join-Path $repoRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $activate) { & $activate }

Write-Host "Available timeframes: 15m 30m 1h"
Write-Host ""
Write-Host "Select option:`n 1) All timeframes`n 2) 1-hour`n 3) Short-term (15m,30m)`n 4) Medium-term (30m,1h)`n 5) Custom"
$choice = Read-Host "Enter choice [1-5]"

switch ($choice) {
    '1' { $tfs = '' }
    '2' { $tfs = '1h' }
    '3' { $tfs = '15m 30m' }
    '4' { $tfs = '30m 1h' }
    '5' { $tfs = Read-Host 'Enter timeframes (space separated), e.g. 15m 30m 1h' }
    default { $tfs = '' }
}

$scriptPath = Join-Path $repoRoot 'train_with_args.py'
if ([string]::IsNullOrWhiteSpace($tfs)) {
    python $scriptPath
} else {
    python $scriptPath --timeframes $tfs
}
Pause
