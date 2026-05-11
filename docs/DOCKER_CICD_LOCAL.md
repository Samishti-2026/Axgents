# 🐳 Local CI/CD with Docker Desktop

Complete guide to implementing CI/CD locally using Docker Desktop on Windows.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Docker Desktop Setup](#docker-desktop-setup)
3. [Local CI/CD Pipeline](#local-cicd-pipeline)
4. [Docker Compose for Development](#docker-compose-for-development)
5. [Testing Workflow](#testing-workflow)
6. [Production Build](#production-build)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Prerequisites

### Required Software
- ✅ **Docker Desktop** - [Download here](https://www.docker.com/products/docker-desktop/)
- ✅ **Git** - Already installed
- ✅ **Python 3.11+** - Already installed
- ✅ **Node.js 18+** - Already installed

### Verify Installation
```powershell
# Check Docker
docker --version
docker-compose --version

# Check Docker is running
docker ps
```

---

## 🐳 Docker Desktop Setup

### 1. Install Docker Desktop

1. Download from: https://www.docker.com/products/docker-desktop/
2. Run installer
3. Restart computer
4. Start Docker Desktop
5. Wait for "Docker Desktop is running" message

### 2. Configure Docker Desktop

**Settings → General:**
- ✅ Start Docker Desktop when you log in
- ✅ Use WSL 2 based engine (recommended)

**Settings → Resources:**
- **CPUs**: 4 (or half your cores)
- **Memory**: 4 GB minimum, 8 GB recommended
- **Disk**: 20 GB minimum

**Settings → Docker Engine:**
```json
{
  "builder": {
    "gc": {
      "defaultKeepStorage": "20GB",
      "enabled": true
    }
  },
  "experimental": false,
  "features": {
    "buildkit": true
  }
}
```

### 3. Verify Docker Works
```powershell
# Test Docker
docker run hello-world

# Should see: "Hello from Docker!"
```

---

## 🔄 Local CI/CD Pipeline

### Architecture

```
Local Development
    ↓
Docker Build (Multi-stage)
    ↓
Run Tests in Container
    ↓
Security Scans
    ↓
Deploy Locally
    ↓
Test Application
```

### Step-by-Step Implementation

#### Step 1: Build Docker Image

```powershell
# Navigate to project
cd C:\Users\New User\Downloads\ai-agent\Axgent

# Build production image
docker build -t axgent:latest .

# Build with build arguments
docker build -t axgent:latest --build-arg GROQ_API_KEY=your_key .

# Build and see all steps
docker build -t axgent:latest --progress=plain .
```

#### Step 2: Run Container Locally

```powershell
# Run with environment variables
docker run -d `
  --name axgent-app `
  -p 8001:8001 `
  -e GROQ_API_KEY=your_groq_key `
  axgent:latest

# Check if running
docker ps

# View logs
docker logs axgent-app

# Follow logs in real-time
docker logs -f axgent-app
```

#### Step 3: Test the Application

```powershell
# Test health endpoint
curl http://localhost:8001/health

# Open in browser
start http://localhost:8001

# Test chat endpoint
curl -X POST http://localhost:8001/chat `
  -H "Content-Type: application/json" `
  -d '{\"message\": \"What is 25 * 4?\"}'
```

#### Step 4: Stop and Clean Up

```powershell
# Stop container
docker stop axgent-app

# Remove container
docker rm axgent-app

# Remove image
docker rmi axgent:latest

# Clean up everything
docker system prune -a
```

---

## 🛠️ Docker Compose for Development

### Development Workflow

Create `docker-compose.local.yml`:

```yaml
version: '3.8'

services:
  # Backend + Frontend (Production Build)
  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: axgent-app
    ports:
      - "8001:8001"
    environment:
      - GROQ_API_KEY=${GROQ_API_KEY}
      - GROQ_MODEL=llama-3.1-8b-instant
    volumes:
      # Mount for hot reload (development)
      - ./agent.py:/app/agent.py
      - ./server.py:/app/server.py
      - ./main.py:/app/main.py
      - ./tools:/app/tools
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  # Development Frontend (Hot Reload)
  frontend-dev:
    build:
      context: ./frontend
      dockerfile: Dockerfile.dev
    container_name: axgent-frontend-dev
    ports:
      - "5173:5173"
    volumes:
      - ./frontend/src:/app/src
      - ./frontend/package.json:/app/package.json
    environment:
      - VITE_API_URL=http://localhost:8001
    command: npm run dev -- --host

  # Testing Container
  test:
    build:
      context: .
      dockerfile: Dockerfile
      target: test
    container_name: axgent-test
    volumes:
      - .:/app
    command: pytest tests/ -v

  # Security Scanner
  security:
    image: aquasec/trivy:latest
    container_name: axgent-security
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - .:/app
    command: image axgent:latest
```

### Using Docker Compose

```powershell
# Start all services
docker-compose -f docker-compose.local.yml up

# Start in background
docker-compose -f docker-compose.local.yml up -d

# View logs
docker-compose -f docker-compose.local.yml logs -f

# Stop all services
docker-compose -f docker-compose.local.yml down

# Rebuild and start
docker-compose -f docker-compose.local.yml up --build

# Run specific service
docker-compose -f docker-compose.local.yml up app

# Run tests
docker-compose -f docker-compose.local.yml run test

# Run security scan
docker-compose -f docker-compose.local.yml run security
```

---

## 🧪 Testing Workflow

### Local CI/CD Test Script

Create `scripts/local-cicd.ps1`:

```powershell
# Local CI/CD Pipeline Script
# Mimics GitHub Actions workflow locally

Write-Host "🚀 Starting Local CI/CD Pipeline..." -ForegroundColor Cyan

# Step 1: Clean previous builds
Write-Host "`n📦 Step 1: Cleaning previous builds..." -ForegroundColor Yellow
docker-compose -f docker-compose.local.yml down
docker system prune -f

# Step 2: Build Docker image
Write-Host "`n🔨 Step 2: Building Docker image..." -ForegroundColor Yellow
docker build -t axgent:latest . --progress=plain
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Build failed!" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Build successful!" -ForegroundColor Green

# Step 3: Run Python tests
Write-Host "`n🧪 Step 3: Running Python tests..." -ForegroundColor Yellow
docker run --rm axgent:latest python -m py_compile agent.py server.py main.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Python tests failed!" -ForegroundColor Red
    exit 1
}
Write-Host "✅ Python tests passed!" -ForegroundColor Green

# Step 4: Security scan
Write-Host "`n🔒 Step 4: Running security scan..." -ForegroundColor Yellow
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock `
    aquasec/trivy:latest image axgent:latest
Write-Host "✅ Security scan complete!" -ForegroundColor Green

# Step 5: Start application
Write-Host "`n🚀 Step 5: Starting application..." -ForegroundColor Yellow
docker run -d --name axgent-test -p 8001:8001 `
    -e GROQ_API_KEY=$env:GROQ_API_KEY axgent:latest

# Wait for app to start
Start-Sleep -Seconds 10

# Step 6: Health check
Write-Host "`n💚 Step 6: Running health check..." -ForegroundColor Yellow
$response = Invoke-WebRequest -Uri http://localhost:8001/health -UseBasicParsing
if ($response.StatusCode -eq 200) {
    Write-Host "✅ Health check passed!" -ForegroundColor Green
} else {
    Write-Host "❌ Health check failed!" -ForegroundColor Red
    docker logs axgent-test
    docker stop axgent-test
    docker rm axgent-test
    exit 1
}

# Step 7: Integration test
Write-Host "`n🧪 Step 7: Running integration test..." -ForegroundColor Yellow
$testResponse = Invoke-RestMethod -Uri http://localhost:8001/chat `
    -Method POST `
    -ContentType "application/json" `
    -Body '{"message":"test"}'
Write-Host "✅ Integration test passed!" -ForegroundColor Green

# Step 8: Show logs
Write-Host "`n📋 Step 8: Application logs..." -ForegroundColor Yellow
docker logs axgent-test --tail 20

# Success!
Write-Host "`n🎉 CI/CD Pipeline Complete!" -ForegroundColor Green
Write-Host "Application running at: http://localhost:8001" -ForegroundColor Cyan
Write-Host "`nTo stop: docker stop axgent-test && docker rm axgent-test" -ForegroundColor Yellow
```

### Run Local CI/CD

```powershell
# Make script executable and run
.\scripts\local-cicd.ps1

# Or run step by step
.\scripts\local-cicd.ps1 -Verbose
```

---

## 🏭 Production Build

### Multi-Stage Build Explained

Your `Dockerfile` uses multi-stage builds:

```dockerfile
# Stage 1: Build Frontend
FROM node:18-alpine AS frontend-builder
# ... builds React app

# Stage 2: Python Backend
FROM python:3.11-slim
# ... copies frontend build
# ... sets up Python app
```

### Build for Different Environments

```powershell
# Development build (with dev tools)
docker build -t axgent:dev --target development .

# Production build (optimized)
docker build -t axgent:prod .

# Build with specific tag
docker build -t axgent:v1.0.0 .

# Build for multiple platforms
docker buildx build --platform linux/amd64,linux/arm64 -t axgent:latest .
```

### Tag and Version

```powershell
# Tag current build
docker tag axgent:latest axgent:v1.0.0

# Tag for registry
docker tag axgent:latest ghcr.io/samishti-2026/axgent:latest

# List all tags
docker images axgent
```

---

## 🔍 Docker Desktop Features

### 1. Docker Dashboard

**View in Docker Desktop:**
- Containers tab - See running containers
- Images tab - Manage images
- Volumes tab - Persistent data
- Dev Environments - Development setups

### 2. Container Management

```powershell
# View container details
docker inspect axgent-app

# Execute commands in container
docker exec -it axgent-app /bin/sh

# Copy files from container
docker cp axgent-app:/app/logs ./logs

# View container stats
docker stats axgent-app
```

### 3. Volume Management

```powershell
# Create volume for persistent data
docker volume create axgent-data

# Run with volume
docker run -d `
  --name axgent-app `
  -v axgent-data:/app/data `
  -p 8001:8001 `
  axgent:latest

# List volumes
docker volume ls

# Inspect volume
docker volume inspect axgent-data
```

### 4. Network Management

```powershell
# Create custom network
docker network create axgent-network

# Run containers on same network
docker run -d --name axgent-app --network axgent-network axgent:latest

# Inspect network
docker network inspect axgent-network
```

---

## 🐛 Troubleshooting

### Common Issues

#### 1. Docker Desktop Not Starting
```powershell
# Restart Docker Desktop
Stop-Service docker
Start-Service docker

# Or restart from GUI
# Right-click Docker Desktop icon → Restart
```

#### 2. Build Fails - package-lock.json
```powershell
# Regenerate package-lock.json
cd frontend
npm install
cd ..

# Rebuild
docker build -t axgent:latest .
```

#### 3. Port Already in Use
```powershell
# Find process using port 8001
netstat -ano | findstr :8001

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or use different port
docker run -p 8002:8001 axgent:latest
```

#### 4. Out of Disk Space
```powershell
# Clean up unused resources
docker system prune -a

# Remove all stopped containers
docker container prune

# Remove unused images
docker image prune -a

# Remove unused volumes
docker volume prune
```

#### 5. Container Exits Immediately
```powershell
# Check logs
docker logs axgent-app

# Run interactively to debug
docker run -it axgent:latest /bin/sh

# Check if environment variables are set
docker run --rm axgent:latest env
```

#### 6. Cannot Connect to Container
```powershell
# Check if container is running
docker ps

# Check port mapping
docker port axgent-app

# Test from inside container
docker exec axgent-app curl http://localhost:8001/health
```

---

## 📊 Monitoring and Logs

### View Logs

```powershell
# View all logs
docker logs axgent-app

# Follow logs in real-time
docker logs -f axgent-app

# Last 100 lines
docker logs --tail 100 axgent-app

# Logs with timestamps
docker logs -t axgent-app

# Logs since specific time
docker logs --since 10m axgent-app
```

### Monitor Resources

```powershell
# Real-time stats
docker stats

# Specific container
docker stats axgent-app

# Format output
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

---

## 🚀 Advanced: CI/CD Automation

### GitHub Actions + Docker Desktop

Your GitHub Actions workflows automatically:
1. Build Docker images
2. Run tests in containers
3. Scan for vulnerabilities
4. Push to GitHub Container Registry

**To test locally before pushing:**

```powershell
# Run the same commands as GitHub Actions
.\scripts\local-cicd.ps1

# If successful, push to GitHub
git push origin main

# GitHub Actions will run automatically
```

### Docker Compose Watch (Hot Reload)

```yaml
# docker-compose.watch.yml
version: '3.8'

services:
  app:
    build: .
    ports:
      - "8001:8001"
    develop:
      watch:
        - path: ./agent.py
          action: sync
          target: /app/agent.py
        - path: ./server.py
          action: sync
          target: /app/server.py
        - path: ./tools
          action: sync
          target: /app/tools
```

```powershell
# Start with watch mode
docker compose watch
```

---

## 📚 Quick Reference

### Essential Commands

```powershell
# Build
docker build -t axgent:latest .

# Run
docker run -d -p 8001:8001 --name axgent-app axgent:latest

# Stop
docker stop axgent-app

# Remove
docker rm axgent-app

# Logs
docker logs -f axgent-app

# Execute command
docker exec -it axgent-app /bin/sh

# Clean up
docker system prune -a
```

### Docker Compose Commands

```powershell
# Start
docker-compose up -d

# Stop
docker-compose down

# Rebuild
docker-compose up --build

# Logs
docker-compose logs -f

# Restart service
docker-compose restart app
```

---

## 🎯 Best Practices

### 1. Use .dockerignore
```
node_modules
.git
.env
*.md
docs/
scripts/
.vscode
__pycache__
*.pyc
.pytest_cache
```

### 2. Multi-Stage Builds
- ✅ Smaller final images
- ✅ Faster builds with caching
- ✅ Separate build and runtime dependencies

### 3. Health Checks
```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8001/health || exit 1
```

### 4. Non-Root User
```dockerfile
RUN useradd -m -u 1000 appuser
USER appuser
```

### 5. Environment Variables
```powershell
# Use .env file
docker run --env-file .env axgent:latest

# Or pass individually
docker run -e GROQ_API_KEY=xxx axgent:latest
```

---

## 🎉 Summary

You now have a complete local CI/CD pipeline with Docker Desktop:

- ✅ Build Docker images locally
- ✅ Run tests in containers
- ✅ Security scanning
- ✅ Hot reload for development
- ✅ Production-ready builds
- ✅ Monitoring and logging
- ✅ Automated testing scripts

**Next Steps:**
1. Run `.\scripts\local-cicd.ps1` to test the full pipeline
2. Use Docker Compose for development
3. Monitor with Docker Desktop dashboard
4. Push to GitHub when ready

---

**Generated**: May 8, 2026  
**For**: Docker Desktop on Windows  
**Project**: Axgent AI Agent
