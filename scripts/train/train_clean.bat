@echo off
chcp 65001 >nul
echo.
echo ========================================
echo   Clean and Retrain All Models
echo ========================================
echo.
python train_with_args.py --clean
echo.
echo Training completed!
pause
