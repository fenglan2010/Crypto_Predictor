# Train all models
# Activates virtualenv (if present) and runs train_with_args.py
$repoRoot = Join-Path $PSScriptRoot '..\..'
$activate = Join-Path $repoRoot '.venv\Scripts\Activate.ps1'
if (Test-Path $activate) { & $activate }
$scriptPath = Join-Path $repoRoot 'train_with_args.py'
python $scriptPath
Pause
