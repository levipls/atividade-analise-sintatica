@echo off
chcp 65001 >nul
set PYTHONUTF8=1
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (
    if "%~1"=="" (py -3 main.py examples\combate.rsp) else (py -3 main.py %*)
) else (
    if "%~1"=="" (python main.py examples\combate.rsp) else (python main.py %*)
)
set result=%errorlevel%
echo.
if "%~1"=="" pause
exit /b %result%
