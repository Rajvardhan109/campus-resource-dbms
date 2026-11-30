@echo off
title Push Capstone Project to GitHub
color 0B
cls

echo ===============================================================================
echo                PUSH CAMPUS DBMS CAPSTONE TO GITHUB
echo ===============================================================================
echo.
echo Current Remote URL:
git remote -v
echo.
echo NOTE: Make sure you have created the empty repository on GitHub first:
echo       https://github.com/new  (Repository name: campus-resource-dbms)
echo.
echo Press any key to start push...
pause >nul
echo.
echo Pushing branch 'main' to GitHub origin...
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ===============================================================================
    echo [SUCCESS] Project and Report successfully pushed to GitHub!
    echo ===============================================================================
) else (
    echo.
    echo [!] Push failed. If your repo has a different name or URL, run:
    echo     git remote set-url origin https://github.com/Rajvardhan109/<YOUR_REPO_NAME>.git
    echo     git push -u origin main
)

echo.
pause
