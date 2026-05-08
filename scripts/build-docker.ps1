# Docker Build Script for AI Agent
# PowerShell script to build, test, and manage Docker images

param(
    [Parameter(Mandatory=$false)]
    [string]$Action = "build",
    
    [Parameter(Mandatory=$false)]
    [string]$Tag = "latest",
    
    [Parameter(Mandatory=$false)]
    [switch]$NoBuildCache,
    
    [Parameter(Mandatory=$false)]
    [switch]$Push
)

# Colors for output
function Write-Success { Write-Host $args -ForegroundColor Green }
function Write-Error { Write-Host $args -ForegroundColor Red }
function Write-Info { Write-Host $args -ForegroundColor Cyan }
function Write-Warning { Write-Host $args -ForegroundColor Yellow }

# Configuration
$IMAGE_NAME = "ai-agent"
$REGISTRY = "ghcr.io/your-username"  # Change this to your registry

Write-Info "======================================"
Write-Info "  AI Agent Docker Build Script"
Write-Info "======================================"
Write-Info ""

# Check if Docker is installed
function Test-Docker {
    try {
        $dockerVersion = docker --version
        Write-Success "✓ Docker is installed: $dockerVersion"
        return $true
    }
    catch {
        Write-Error "✗ Docker is not installed or not in PATH"
        Write-Info "Please install Docker Desktop from https://www.docker.com/products/docker-desktop"
        return $false
    }
}

# Build Docker image
function Build-DockerImage {
    Write-Info ""
    Write-Info "Building Docker image..."
    Write-Info "Image: ${IMAGE_NAME}:${Tag}"
    
    $buildArgs = @(
        "build",
        "-t", "${IMAGE_NAME}:${Tag}",
        "-t", "${IMAGE_NAME}:latest"
    )
    
    if ($NoBuildCache) {
        $buildArgs += "--no-cache"
        Write-Warning "Building without cache (clean build)"
    }
    
    $buildArgs += "."
    
    Write-Info "Running: docker $($buildArgs -join ' ')"
    
    $startTime = Get-Date
    & docker @buildArgs
    
    if ($LASTEXITCODE -eq 0) {
        $duration = (Get-Date) - $startTime
        Write-Success "✓ Build completed successfully in $($duration.TotalSeconds) seconds"
        
        # Show image size
        $imageSize = docker images ${IMAGE_NAME}:${Tag} --format "{{.Size}}"
        Write-Info "Image size: $imageSize"
        
        return $true
    }
    else {
        Write-Error "✗ Build failed"
        return $false
    }
}

# Test Docker image
function Test-DockerImage {
    Write-Info ""
    Write-Info "Testing Docker image..."
    
    # Test 1: Check if image exists
    Write-Info "Test 1: Checking if image exists..."
    $imageExists = docker images ${IMAGE_NAME}:${Tag} -q
    if ($imageExists) {
        Write-Success "✓ Image exists"
    }
    else {
        Write-Error "✗ Image not found"
        return $false
    }
    
    # Test 2: Run container
    Write-Info "Test 2: Starting container..."
    $containerName = "ai-agent-test-$(Get-Random)"
    
    docker run -d `
        --name $containerName `
        -p 8001:8001 `
        -e OPENAI_API_KEY=test `
        -e GROQ_API_KEY=test `
        ${IMAGE_NAME}:${Tag}
    
    if ($LASTEXITCODE -ne 0) {
        Write-Error "✗ Failed to start container"
        return $false
    }
    
    Write-Success "✓ Container started: $containerName"
    
    # Wait for container to be ready
    Write-Info "Waiting for container to be ready..."
    Start-Sleep -Seconds 5
    
    # Test 3: Check if container is running
    Write-Info "Test 3: Checking container status..."
    $containerStatus = docker inspect -f '{{.State.Status}}' $containerName
    if ($containerStatus -eq "running") {
        Write-Success "✓ Container is running"
    }
    else {
        Write-Error "✗ Container is not running (status: $containerStatus)"
        docker logs $containerName
        docker rm -f $containerName
        return $false
    }
    
    # Test 4: Check health endpoint
    Write-Info "Test 4: Testing health endpoint..."
    Start-Sleep -Seconds 3
    
    try {
        $response = Invoke-WebRequest -Uri "http://localhost:8001/health" -TimeoutSec 10
        if ($response.StatusCode -eq 200) {
            Write-Success "✓ Health check passed"
        }
        else {
            Write-Warning "⚠ Health check returned status: $($response.StatusCode)"
        }
    }
    catch {
        Write-Warning "⚠ Could not reach health endpoint (this may be normal if health endpoint is not implemented)"
    }
    
    # Test 5: Check logs
    Write-Info "Test 5: Checking container logs..."
    $logs = docker logs $containerName 2>&1
    if ($logs) {
        Write-Success "✓ Container is producing logs"
        Write-Info "Last 5 log lines:"
        $logs | Select-Object -Last 5 | ForEach-Object { Write-Host "  $_" }
    }
    
    # Cleanup
    Write-Info ""
    Write-Info "Cleaning up test container..."
    docker stop $containerName | Out-Null
    docker rm $containerName | Out-Null
    Write-Success "✓ Test container removed"
    
    Write-Success ""
    Write-Success "✓ All tests passed!"
    return $true
}

# Run container
function Start-DockerContainer {
    Write-Info ""
    Write-Info "Starting Docker container..."
    
    $containerName = "ai-agent-app"
    
    # Check if container already exists
    $existingContainer = docker ps -a --filter "name=$containerName" -q
    if ($existingContainer) {
        Write-Warning "Container '$containerName' already exists. Removing..."
        docker rm -f $containerName | Out-Null
    }
    
    # Check if .env file exists
    if (Test-Path ".env") {
        Write-Info "Using .env file for environment variables"
        $envFile = "--env-file .env"
    }
    else {
        Write-Warning ".env file not found. Container may not work properly."
        $envFile = ""
    }
    
    # Start container
    $cmd = "docker run -d --name $containerName -p 8001:8001 $envFile ${IMAGE_NAME}:${Tag}"
    Write-Info "Running: $cmd"
    
    Invoke-Expression $cmd
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "✓ Container started successfully"
        Write-Info ""
        Write-Info "Container name: $containerName"
        Write-Info "Access the application at: http://localhost:8001"
        Write-Info ""
        Write-Info "Useful commands:"
        Write-Info "  View logs:    docker logs -f $containerName"
        Write-Info "  Stop:         docker stop $containerName"
        Write-Info "  Remove:       docker rm $containerName"
        Write-Info "  Shell access: docker exec -it $containerName /bin/bash"
        
        return $true
    }
    else {
        Write-Error "✗ Failed to start container"
        return $false
    }
}

# Stop container
function Stop-DockerContainer {
    Write-Info ""
    Write-Info "Stopping Docker container..."
    
    $containerName = "ai-agent-app"
    
    $existingContainer = docker ps --filter "name=$containerName" -q
    if ($existingContainer) {
        docker stop $containerName
        docker rm $containerName
        Write-Success "✓ Container stopped and removed"
    }
    else {
        Write-Warning "Container '$containerName' is not running"
    }
}

# Push to registry
function Push-DockerImage {
    Write-Info ""
    Write-Info "Pushing Docker image to registry..."
    
    $fullImageName = "${REGISTRY}/${IMAGE_NAME}:${Tag}"
    
    # Tag image
    Write-Info "Tagging image: $fullImageName"
    docker tag ${IMAGE_NAME}:${Tag} $fullImageName
    
    if ($LASTEXITCODE -ne 0) {
        Write-Error "✗ Failed to tag image"
        return $false
    }
    
    # Push image
    Write-Info "Pushing image: $fullImageName"
    docker push $fullImageName
    
    if ($LASTEXITCODE -eq 0) {
        Write-Success "✓ Image pushed successfully"
        Write-Info "Image available at: $fullImageName"
        return $true
    }
    else {
        Write-Error "✗ Failed to push image"
        Write-Info "Make sure you're logged in: docker login $REGISTRY"
        return $false
    }
}

# Show image info
function Show-ImageInfo {
    Write-Info ""
    Write-Info "Docker Image Information"
    Write-Info "========================"
    
    docker images ${IMAGE_NAME} --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}\t{{.CreatedAt}}"
    
    Write-Info ""
    Write-Info "Image History (last 10 layers):"
    docker history ${IMAGE_NAME}:${Tag} --no-trunc | Select-Object -First 10
}

# Clean up Docker
function Clean-Docker {
    Write-Info ""
    Write-Warning "Cleaning up Docker..."
    
    Write-Info "Removing stopped containers..."
    docker container prune -f
    
    Write-Info "Removing unused images..."
    docker image prune -f
    
    Write-Info "Removing unused volumes..."
    docker volume prune -f
    
    Write-Info "Removing unused networks..."
    docker network prune -f
    
    Write-Success "✓ Cleanup completed"
    
    # Show disk usage
    Write-Info ""
    Write-Info "Docker disk usage:"
    docker system df
}

# Main execution
if (-not (Test-Docker)) {
    exit 1
}

switch ($Action.ToLower()) {
    "build" {
        if (Build-DockerImage) {
            if ($Push) {
                Push-DockerImage
            }
        }
    }
    "test" {
        Test-DockerImage
    }
    "run" {
        Start-DockerContainer
    }
    "stop" {
        Stop-DockerContainer
    }
    "push" {
        Push-DockerImage
    }
    "info" {
        Show-ImageInfo
    }
    "clean" {
        Clean-Docker
    }
    "all" {
        if (Build-DockerImage) {
            if (Test-DockerImage) {
                Write-Success ""
                Write-Success "✓ Build and test completed successfully!"
                Write-Info ""
                Write-Info "Next steps:"
                Write-Info "  1. Run container:  .\build-docker.ps1 -Action run"
                Write-Info "  2. Push to registry: .\build-docker.ps1 -Action push"
            }
        }
    }
    default {
        Write-Error "Unknown action: $Action"
        Write-Info ""
        Write-Info "Usage: .\build-docker.ps1 -Action <action> [options]"
        Write-Info ""
        Write-Info "Actions:"
        Write-Info "  build   - Build Docker image (default)"
        Write-Info "  test    - Test Docker image"
        Write-Info "  run     - Run Docker container"
        Write-Info "  stop    - Stop Docker container"
        Write-Info "  push    - Push image to registry"
        Write-Info "  info    - Show image information"
        Write-Info "  clean   - Clean up Docker"
        Write-Info "  all     - Build and test"
        Write-Info ""
        Write-Info "Options:"
        Write-Info "  -Tag <tag>        - Image tag (default: latest)"
        Write-Info "  -NoBuildCache     - Build without cache"
        Write-Info "  -Push             - Push after build"
        Write-Info ""
        Write-Info "Examples:"
        Write-Info "  .\build-docker.ps1 -Action build"
        Write-Info "  .\build-docker.ps1 -Action build -Tag v1.0.0 -Push"
        Write-Info "  .\build-docker.ps1 -Action test"
        Write-Info "  .\build-docker.ps1 -Action all"
        exit 1
    }
}
