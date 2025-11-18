@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Train All Cryptocurrency Models
echo ========================================
echo.
python train_with_args.py
echo.
echo Training completed!
pause
