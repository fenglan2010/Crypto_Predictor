@echo off
chcp 65001 >nul
cls
echo.
echo ========================================
echo   Timeframe Selection Training Mode
echo ========================================
echo.
echo Available timeframes: 15m 30m 1h
echo.
echo Please select training mode:
echo.
echo   [1] Train all timeframes
echo   [2] Train 1-hour timeframe
echo   [3] Train short-term (15m, 30m)
echo   [4] Train medium-term (30m, 1h)
echo   [5] Custom timeframe selection
echo   [0] Back to main menu
echo.
set /p choice=Enter your choice [0-5]: 

if "%choice%"=="1" goto all_timeframes
if "%choice%"=="2" goto one_hour
if "%choice%"=="3" goto short_term
if "%choice%"=="4" goto medium_term
if "%choice%"=="5" goto custom_timeframes
if "%choice%"=="0" goto exit
goto exit

:all_timeframes
echo.
echo Training all timeframes...
python train_with_args.py
goto end

:one_hour
echo.
echo Training 1-hour timeframe...
python train_with_args.py --timeframes 1h
goto end

:short_term
echo.
echo Training short-term timeframes (15m, 30m)...
python train_with_args.py --timeframes 15m 30m
goto end

:medium_term
echo.
echo Training medium-term timeframes (30m, 1h)...
python train_with_args.py --timeframes 30m 1h
goto end

:custom_timeframes
echo.
echo Please select timeframes to train (multiple choices):
echo.
echo   [1] 15 minutes
echo   [2] 30 minutes
echo   [3] 1 hour
echo.
set /p timeframes=Enter timeframe numbers (space separated, e.g., 1 2): 

set timeframe_list=
for %%i in (%timeframes%) do (
    if "%%i"=="1" set timeframe_list=!timeframe_list! 15m
    if "%%i"=="2" set timeframe_list=!timeframe_list! 30m
    if "%%i"=="3" set timeframe_list=!timeframe_list! 1h
)

if "!timeframe_list!"=="" (
    echo No timeframes selected, using all timeframes
    python train_with_args.py
) else (
    echo Training timeframes: !timeframe_list!
    python train_with_args.py --timeframes !timeframe_list!
)

:end
echo.
echo Training completed!
pause

:exit
