# Interactive symbol selection for training
$repoRoot = Join-Path $PSScriptRoot '..\..'
$activate = Join-Path $repoRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $activate) { & $activate }

Write-Host "Available symbols: BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT"
Write-Host ""
Write-Host "Select option:`n 1) All symbols`n 2) BTC and ETH`n 3) Main (BTC, ETH, BNB)`n 4) Alt (XRP, SOL)`n 5) Custom"
$choice = Read-Host "Enter choice [1-5]"

switch ($choice) {
    '1' { $symbols = '' }
    '2' { $symbols = 'BTCUSDT ETHUSDT' }
    '3' { $symbols = 'BTCUSDT ETHUSDT BNBUSDT' }
    '4' { $symbols = 'XRPUSDT SOLUSDT' }
    '5' { $symbols = Read-Host 'Enter symbols (space separated), leave empty for all' }
    default { $symbols = '' }
}

$scriptPath = Join-Path $repoRoot 'train_with_args.py'
if ([string]::IsNullOrWhiteSpace($symbols)) {
    python $scriptPath
} else {
    python $scriptPath --symbols $symbols
}
Pause
