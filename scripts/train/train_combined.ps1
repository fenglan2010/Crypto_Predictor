# Combined selection: choose symbols then timeframes
$repoRoot = Join-Path $PSScriptRoot '..\..'
$activate = Join-Path $repoRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $activate) { & $activate }

# Symbols (reuse symbols script logic)
Write-Host "Step 1: Select symbols"
Write-Host "Available symbols: BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT"
Write-Host " 1) All  2) BTC+ETH  3) Main(BTC,ETH,BNB)  4) Alt(XRP,SOL)  5) Custom"
$sChoice = Read-Host "Enter symbol choice [1-5]"
switch ($sChoice) {
    '1' { $symbols = '' }
    '2' { $symbols = 'BTCUSDT ETHUSDT' }
    '3' { $symbols = 'BTCUSDT ETHUSDT BNBUSDT' }
    '4' { $symbols = 'XRPUSDT SOLUSDT' }
    '5' { $symbols = Read-Host 'Enter symbols (space separated), empty for all' }
    default { $symbols = '' }
}

# Timeframes
Write-Host "\nStep 2: Select timeframes"
Write-Host " 1) All  2) 1h  3) Short-term(15m,30m)  4) Medium(30m,1h)  5) Custom"
$tChoice = Read-Host "Enter timeframe choice [1-5]"
switch ($tChoice) {
    '1' { $tfs = '' }
    '2' { $tfs = '1h' }
    '3' { $tfs = '15m 30m' }
    '4' { $tfs = '30m 1h' }
    '5' { $tfs = Read-Host 'Enter timeframes (space separated), e.g. 15m 30m 1h' }
    default { $tfs = '' }
}

# Force?
$force = Read-Host "Force training? [y/N]"
$forceArg = ''
if ($force -match '^[Yy]') { $forceArg = '--force' }

# Build command
$scriptPath = Join-Path $repoRoot 'train_with_args.py'
$cmd = 'python ' + $scriptPath
if (-not [string]::IsNullOrWhiteSpace($symbols)) { $cmd += ' --symbols ' + $symbols }
if (-not [string]::IsNullOrWhiteSpace($tfs)) { $cmd += ' --timeframes ' + $tfs }
if (-not [string]::IsNullOrWhiteSpace($forceArg)) { $cmd += ' ' + $forceArg }

Write-Host "\nExecuting: $cmd"
Invoke-Expression $cmd
Pause
