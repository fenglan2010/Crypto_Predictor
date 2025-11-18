@echo off
chcp 65001 >nul
cls
echo.
echo ========================================
echo   Combined Training Mode
echo ========================================
echo.

:select_symbols
echo Step 1: Select Symbols
echo Available symbols: BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT
echo.
echo Please select symbol mode:
echo.
echo   [1] All symbols
echo   [2] BTC and ETH
echo   [3] Main symbols (BTC, ETH, BNB)
echo   [4] Alt symbols (XRP, SOL)
echo   [5] Custom symbol selection
echo.
set /p symbol_choice=Enter your choice [1-5]: 

if "%symbol_choice%"=="1" (
    set symbol_list=BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT
    goto select_timeframes
)
if "%symbol_choice%"=="2" (
    set symbol_list=BTCUSDT ETHUSDT
    goto select_timeframes
)
if "%symbol_choice%"=="3" (
    set symbol_list=BTCUSDT ETHUSDT BNBUSDT
    goto select_timeframes
)
if "%symbol_choice%"=="4" (
    set symbol_list=XRPUSDT SOLUSDT
    goto select_timeframes
)
if "%symbol_choice%"=="5" goto custom_symbols_select
goto select_symbols

:custom_symbols_select
echo.
echo Please select symbols to train (multiple choices):
echo   [1] BTCUSDT
echo   [2] ETHUSDT  
echo   [3] BNBUSDT
echo   [4] XRPUSDT
echo   [5] SOLUSDT
echo.
set /p symbols=Enter symbol numbers (space separated): 

set symbol_list=
for %%i in (%symbols%) do (
    if "%%i"=="1" set symbol_list=!symbol_list! BTCUSDT
    if "%%i"=="2" set symbol_list=!symbol_list! ETHUSDT
    if "%%i"=="3" set symbol_list=!symbol_list! BNBUSDT
    if "%%i"=="4" set symbol_list=!symbol_list! XRPUSDT
    if "%%i"=="5" set symbol_list=!symbol_list! SOLUSDT
)

if "!symbol_list!"=="" (
    echo No symbols selected, using all symbols
    set symbol_list=BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT
)

:select_timeframes
echo.
echo Step 2: Select Timeframes
echo Available timeframes: 15m 30m 1h
echo.
echo Please select timeframe mode:
echo.
echo   [1] All timeframes
echo   [2] 1-hour timeframe
echo   [3] Short-term (15m, 30m)
echo   [4] Medium-term (30m, 1h)
echo   [5] Custom timeframe selection
echo.
set /p timeframe_choice=Enter your choice [1-5]: 

if "%timeframe_choice%"=="1" (
    set timeframe_list=15m 30m 1h
    goto start_training
)
if "%timeframe_choice%"=="2" (
    set timeframe_list=1h
    goto start_training
)
if "%timeframe_choice%"=="3" (
    set timeframe_list=15m 30m
    goto start_training
)
if "%timeframe_choice%"=="4" (
    set timeframe_list=30m 1h
    goto start_training
)
if "%timeframe_choice%"=="5" goto custom_timeframes_select
goto select_timeframes

:custom_timeframes_select
echo.
echo Please select timeframes to train (multiple choices):
echo   [1] 15 minutes
echo   [2] 30 minutes
echo   [3] 1 hour
echo.
set /p timeframes=Enter timeframe numbers (space separated): 

set timeframe_list=
for %%i in (%timeframes%) do (
    if "%%i"=="1" set timeframe_list=!timeframe_list! 15m
    if "%%i"=="2" set timeframe_list=!timeframe_list! 30m
    if "%%i"=="3" set timeframe_list=!timeframe_list! 1h
)

if "!timeframe_list!"=="" (
    echo No timeframes selected, using all timeframes
    set timeframe_list=15m 30m 1h
)

:start_training
echo.
echo Step 3: Training Options
set /p force_train=Force training? [y/N]: 

set force_arg=
if /i "!force_train!"=="y" set force_arg=--force

echo.
echo ========================================
echo   Training Configuration Summary
echo ========================================
echo   Symbols: !symbol_list!
echo   Timeframes: !timeframe_list!
echo   Force training: !force_train!
echo ========================================
echo.
set /p confirm=Confirm to start training? [Y/n]: 

if /i "!confirm!"=="n" (
    echo Training cancelled
    pause
    exit /b
)

echo.
echo Starting training...
python train_with_args.py --symbols !symbol_list! --timeframes !timeframe_list! !force_arg!

echo.
echo Training completed!
pause
