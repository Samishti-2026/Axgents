# Rebuild and restart Axgent Docker container

Write-Host "=== Axgent Docker Rebuild Script ===" -ForegroundColor Cyan
Write-Host ""

# Stop and remove old container
Write-Host "Stopping old container..." -ForegroundColor Yellow
docker stop axgent-app 2>$null
docker rm axgent-app 2>$null

# Build new image
Write-Host "Building Docker image..." -ForegroundColor Yellow
docker build -t axgent:latest .

if ($LASTEXITCODE -ne 0) {
    Write-Host "Build failed!" -ForegroundColor Red
    exit 1
}

# Run new container
Write-Host "Starting new container..." -ForegroundColor Yellow
$containerId = docker run -d -p 8001:8001 --name axgent-app --env-file .env axgent:latest

if ($LASTEXITCODE -ne 0) {
    Write-Host "Failed to start container!" -ForegroundColor Red
    exit 1
}

Write-Host "Container started: $containerId" -ForegroundColor Green

# Wait for startup
Write-Host "Waiting for application to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Check logs
Write-Host ""
Write-Host "=== Container Logs ===" -ForegroundColor Cyan
docker logs axgent-app

# Test health endpoint
Write-Host ""
Write-Host "=== Testing Health Endpoint ===" -ForegroundColor Cyan
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8001/health" -Method Get
    Write-Host "Health check: OK" -ForegroundColor Green
    Write-Host "Model: $($response.model)" -ForegroundColor Green
} catch {
    Write-Host "Health check failed: $_" -ForegroundColor Red
}

# Test frontend
Write-Host ""
Write-Host "=== Testing Frontend ===" -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8001/" -Method Get
    if ($response.StatusCode -eq 200) {
        Write-Host "Frontend: OK (Status $($response.StatusCode))" -ForegroundColor Green
    } else {
        Write-Host "Frontend: Status $($response.StatusCode)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "Frontend test failed: $_" -ForegroundColor Red
}

Write-Host ""
Write-Host "=== Done! ===" -ForegroundColor Cyan
Write-Host "Access the application at: http://localhost:8001" -ForegroundColor Green
Write-Host ""
Write-Host "Useful commands:" -ForegroundColor Yellow
Write-Host "  docker logs axgent-app          - View logs"
Write-Host "  docker logs -f axgent-app       - Follow logs"
Write-Host "  docker restart axgent-app       - Restart container"
Write-Host "  docker stop axgent-app          - Stop container"
Write-Host ""
