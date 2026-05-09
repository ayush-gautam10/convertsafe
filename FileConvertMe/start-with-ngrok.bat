@echo off
REM Quick launcher for ConvertSafe with ngrok tunnel
REM This script opens Flask server and ngrok in separate windows

echo.
echo ================================================
echo   ConvertSafe - Flask Server + ngrok Tunnel
echo ================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Please install Python first.
    pause
    exit /b 1
)

REM Check if ngrok exists
if not exist "%USERPROFILE%\ngrok\ngrok.exe" (
    echo ERROR: ngrok not found at %USERPROFILE%\ngrok\
    echo Please run: .\setup-ngrok.ps1
    pause
    exit /b 1
)

REM Start Flask server in new window
echo Starting Flask server on port 5000...
start "ConvertSafe Flask Server" cmd /k python convertsafe_production.py

REM Wait for Flask to start
timeout /t 2 /nobreak

REM Start ngrok tunnel in new window
echo Starting ngrok tunnel...
start "ngrok Tunnel" cmd /k "%USERPROFILE%\ngrok\ngrok.exe" http 5000

REM Open ngrok dashboard
timeout /t 3 /nobreak
echo.
echo ================================================
echo   ngrok Dashboard will open in 2 seconds...
echo ================================================
echo.
timeout /t 2 /nobreak

REM Try to open dashboard in default browser
start "" "http://127.0.0.1:4040"

echo.
echo ================================================
echo   Setup Complete!
echo ================================================
echo.
echo Flask Server: http://localhost:5000
echo ngrok Dashboard: http://127.0.0.1:4040
echo.
echo Your public URL will appear in the ngrok window.
echo Share that URL with testers!
echo.
echo Press Ctrl+C in either window to stop.
echo.
pause
