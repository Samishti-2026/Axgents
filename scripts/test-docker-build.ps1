# Simple Docker build test
Write-Host "Testing Docker build..." -ForegroundColor Cyan

# Set environment
$env:GROQ_API_KEY = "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"

# Build image
Write-Host "`nBuilding Docker image..." -ForegroundColor Yellow
docker build -t axgent:test .

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nBuild successful!" -ForegroundColor Green
    
    # Show image info
    Write-Host "`nImage information:" -ForegroundColor Cyan
    docker images axgent:test
    
    # Run container
    Write-Host "`nStarting container..." -ForegroundColor Yellow
    docker run -d --name axgent-test -p 8001:8001 -e GROQ_API_KEY=$env:GROQ_API_KEY axgent:test
    
    Write-Host "`nWaiting 10 seconds for startup..." -ForegroundColor Cyan
    Start-Sleep -Seconds 10
    
    # Test health
    Write-Host "`nTesting health endpoint..." -ForegroundColor Yellow
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8001/health" -UseBasicParsing
        Write-Host "Health check: $($response.StatusCode)" -ForegroundColor Green
        Write-Host "`nSUCCESS! Application is running at http://localhost:8001" -ForegroundColor Green
    } catch {
        Write-Host "Health check failed: $_" -ForegroundColor Red
        Write-Host "`nContainer logs:" -ForegroundColor Yellow
        docker logs axgent-test
    }
    
    Write-Host "`nTo stop: docker stop axgent-test && docker rm axgent-test" -ForegroundColor Cyan
} else {
    Write-Host "`nBuild failed!" -ForegroundColor Red
}
