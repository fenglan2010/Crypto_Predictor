@echo off
chcp 65001 >nul
cls

:menu
echo.
echo ========================================
echo   Cryptocurrency Model Training Tool
echo ========================================
echo.
echo Please select training mode:
echo.
echo   [1] Train all models (default)
echo   [2] Train by symbol selection
echo   [3] Train by timeframe selection
echo   [4] Force retrain all models
echo   [5] Clean and retrain all models
echo   [6] Custom training parameters
echo   [0] Exit
echo.
set /p choice=Enter your choice [0-6]: 

if "%choice%"=="" goto train_all
if "%choice%"=="1" goto train_all
if "%choice%"=="2" goto train_symbols
if "%choice%"=="3" goto train_timeframes
if "%choice%"=="4" goto train_force
if "%choice%"=="5" goto train_clean
if "%choice%"=="6" goto train_custom
if "%choice%"=="0" goto exit

goto train_all

:train_all
echo.
echo Training all symbols and timeframes...
python train_with_args.py
pause
goto menu

:train_symbols
echo.
call train_symbols.bat
goto menu

:train_timeframes
echo.
call train_timeframes.bat
goto menu

:train_force
echo.
echo Force retraining all models...
python train_with_args.py --force
pause
goto menu

:train_clean
echo.
echo Cleaning and retraining all models...
python train_with_args.py --clean
pause
goto menu

:train_custom
echo.
echo Custom training parameters:
echo Available symbols: BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT
echo Available timeframes: 15m 30m 1h
echo.
set /p custom_symbols=Enter symbols (space separated, empty for all): 
set /p custom_timeframes=Enter timeframes (space separated, empty for all): 
set /p custom_force=Force training? [y/N]: 

set custom_args=
if not "%custom_symbols%"=="" set custom_args=--symbols %custom_symbols%
if not "%custom_timeframes%"=="" set custom_args=%custom_args% --timeframes %custom_timeframes%
if /i "%custom_force%"=="y" set custom_args=%custom_args% --force

echo.
echo Executing: python train_with_args.py %custom_args%
python train_with_args.py %custom_args%
pause
goto menu

:exit
echo.
echo Thank you for using!
timeout /t 2 >nul
