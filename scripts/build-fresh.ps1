# Build Docker image without cache
Write-Host "Building Docker image (no cache)..." -ForegroundColor Cyan

$env:GROQ_API_KEY = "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"

docker build --no-cache -t axgent:latest .

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nBuild successful!" -ForegroundColor Green
    docker images axgent:latest
} else {
    Write-Host "`nBuild failed!" -ForegroundColor Red
}
