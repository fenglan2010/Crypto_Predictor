# Training menu (PowerShell)
cls
while ($true) {
    Write-Host ""
    Write-Host "========================================="
    Write-Host "  Cryptocurrency Model Training Tool"
    Write-Host "========================================="
    Write-Host " 1) Train all models (default)"
    Write-Host " 2) Train by symbol selection"
    Write-Host " 3) Train by timeframe selection"
    Write-Host " 4) Force retrain all models"
    Write-Host " 5) Clean and retrain all models"
    Write-Host " 6) Combined selection"
    Write-Host " 0) Exit"
    $choice = Read-Host "Enter your choice [0-6]"
    switch ($choice) {
        '' { & "$PSScriptRoot\train_all.ps1" }
        '1' { & "$PSScriptRoot\train_all.ps1" }
        '2' { & "$PSScriptRoot\train_symbols.ps1" }
        '3' { & "$PSScriptRoot\train_timeframes.ps1" }
        '4' { & "$PSScriptRoot\train_force.ps1" }
        '5' { & "$PSScriptRoot\train_clean.ps1" }
        '6' { & "$PSScriptRoot\train_combined.ps1" }
        '0' { break }
        default { Write-Host "Invalid choice, try again." }
    }
}
Write-Host "Exiting."
