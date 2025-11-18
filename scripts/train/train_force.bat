@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Force Retrain All Models
echo ========================================
echo.
python train_with_args.py --force
echo.
echo Training completed!
pause
