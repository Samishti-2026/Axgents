@echo off
REM Quick launcher for CI/CD pipeline
REM Sets environment variables and runs PowerShell script

echo.
echo ========================================
echo   Setting up environment...
echo ========================================
echo.

REM Set API key from .env file
set GROQ_API_KEY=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
set GROQ_MODEL=llama-3.1-8b-instant

echo API Key configured
echo.
echo ========================================
echo   Running CI/CD Pipeline...
echo ========================================
echo.

REM Run PowerShell script
powershell -ExecutionPolicy Bypass -File .\scripts\local-cicd.ps1

echo.
echo ========================================
echo   Pipeline execution complete!
echo ========================================
echo.
pause
