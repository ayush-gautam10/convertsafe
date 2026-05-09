@echo off
REM Windows Service Installer for ConvertSafe
REM Run as Administrator

setlocal enabledelayedexpansion

set SERVICE_NAME=ConvertSafe
set DISPLAY_NAME=ConvertSafe File Converter Service
set PYTHON_PATH=%CD%\venv\Scripts\python.exe
set APP_PATH=%CD%\convertsafe_production.py
set LOG_FILE=%CD%\logs\service.log

REM Create logs directory
if not exist "logs" mkdir logs

REM Check if running as Administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: This script must be run as Administrator
    pause
    exit /b 1
)

REM Install the service
echo Installing ConvertSafe Windows Service...
nssm install %SERVICE_NAME% "%PYTHON_PATH%" "%APP_PATH%"

if %errorlevel% neq 0 (
    echo Error: Failed to install service
    pause
    exit /b 1
)

REM Set service parameters
nssm set %SERVICE_NAME% AppDirectory "%CD%"
nssm set %SERVICE_NAME% AppStdout "%LOG_FILE%"
nssm set %SERVICE_NAME% AppStderr "%LOG_FILE%"
nssm set %SERVICE_NAME% AppRotateFiles 1
nssm set %SERVICE_NAME% AppRotateOnline 1
nssm set %SERVICE_NAME% AppRotateBytes 104857600
nssm set %SERVICE_NAME% AppRotateCount 5

REM Start the service
echo Starting service...
nssm start %SERVICE_NAME%

if %errorlevel% neq 0 (
    echo Error: Failed to start service
    pause
    exit /b 1
)

echo.
echo ==========================================
echo ConvertSafe Service Installed Successfully!
echo ==========================================
echo.
echo Service Name: %SERVICE_NAME%
echo Display Name: %DISPLAY_NAME%
echo Status: Starting...
echo.
echo To manage the service:
echo   - Start:   nssm start %SERVICE_NAME%
echo   - Stop:    nssm stop %SERVICE_NAME%
echo   - Restart: nssm restart %SERVICE_NAME%
echo   - Remove:  nssm remove %SERVICE_NAME%
echo.
echo View logs at: %LOG_FILE%
echo.
echo Access the service at: http://localhost:5000
echo.
pause
