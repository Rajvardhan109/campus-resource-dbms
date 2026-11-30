@echo off
title Smart Campus DBMS Capstone Verification & Interactive Demonstration Portal
color 0A
cls

echo ===============================================================================
echo        SMART CAMPUS RESOURCE ^& LAB BOOKING SYSTEM (ETCCMS304)
echo           B.Tech CSE / Data Science / Cyber Security Capstone
echo ===============================================================================
echo.
echo [1/3] Verifying Database Engine ^& Running Master Verification Suite...
echo.

python engine\run_suite.py
if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [!] Test Suite encountered an error. Please check Python dependencies.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo ===============================================================================
echo [2/3] Master Test Suite PASSED! 
echo [3/3] Launching Interactive Demonstration Dashboard...
echo ===============================================================================
echo.
echo Dashboard URL: http://127.0.0.1:8080
echo Press Ctrl+C in this window when you wish to stop the server.
echo.

start "" "http://127.0.0.1:8080"
python dashboard\app.py

pause
