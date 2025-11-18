@echo off
chcp 65001 >nul
cls
echo.
echo ========================================
echo   Symbol Selection Training Mode
echo ========================================
echo.
echo Available symbols: BTCUSDT ETHUSDT BNBUSDT XRPUSDT SOLUSDT
echo.
echo Please select training mode:
echo.
echo   [1] Train all symbols
echo   [2] Train BTC and ETH
echo   [3] Train main symbols (BTC, ETH, BNB)
echo   [4] Train alt symbols (XRP, SOL)
echo   [5] Custom symbol selection
echo   [0] Back to main menu
echo.
set /p choice=Enter your choice [0-5]: 

if "%choice%"=="1" goto all_symbols
if "%choice%"=="2" goto btc_eth
if "%choice%"=="3" goto main_symbols
if "%choice%"=="4" goto alt_symbols
if "%choice%"=="5" goto custom_symbols
if "%choice%"=="0" goto exit
goto exit

:all_symbols
echo.
echo Training all symbols...
python train_with_args.py
goto end

:btc_eth
echo.
echo Training BTC and ETH...
python train_with_args.py --symbols BTCUSDT ETHUSDT
goto end

:main_symbols
echo.
echo Training main symbols (BTC, ETH, BNB)...
python train_with_args.py --symbols BTCUSDT ETHUSDT BNBUSDT
goto end

:alt_symbols
echo.
echo Training alt symbols (XRP, SOL)...
python train_with_args.py --symbols XRPUSDT SOLUSDT
goto end

:custom_symbols
echo.
echo Please select symbols to train (multiple choices):
echo.
echo   [1] BTCUSDT
echo   [2] ETHUSDT  
echo   [3] BNBUSDT
echo   [4] XRPUSDT
echo   [5] SOLUSDT
echo.
set /p symbols=Enter symbol numbers (space separated, e.g., 1 2 3): 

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
    python train_with_args.py
) else (
    echo Training symbols: !symbol_list!
    python train_with_args.py --symbols !symbol_list!
)

:end
echo.
echo Training completed!
pause

:exit
