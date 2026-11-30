@echo off
setlocal
if not exist "%~dp0scripts\start-windows.ps1" (
    echo Download or clone the full repository, extract it, then open this file from the project folder.
    pause
    exit /b 1
)
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\start-windows.ps1" %*
if errorlevel 1 (
    echo Startup failed. See the error above.
    pause
    exit /b 1
)
