# Clean and retrain all models
$repoRoot = Join-Path $PSScriptRoot '..\..'
$activate = Join-Path $repoRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $activate) { & $activate }
$scriptPath = Join-Path $repoRoot 'train_with_args.py'
python $scriptPath --clean
Pause
