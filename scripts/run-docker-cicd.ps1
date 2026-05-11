# Simple wrapper to run CI/CD pipeline with environment variables
# Usage: .\run-docker-cicd.ps1

# Set environment variables
$env:GROQ_API_KEY = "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"
$env:GROQ_MODEL = "llama-3.1-8b-instant"

Write-Host "Environment variables set" -ForegroundColor Green
Write-Host "GROQ_API_KEY: $($env:GROQ_API_KEY.Substring(0, 20))..." -ForegroundColor Cyan
Write-Host ""

# Run the CI/CD pipeline
& ".\scripts\local-cicd.ps1"
