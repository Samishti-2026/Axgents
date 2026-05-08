# 🐳 Docker Build Guide for AI Agent

Complete guide to building, running, and managing Docker images for your AI Agent project.

---

## 📋 Table of Contents

1. [Prerequisites](#prerequisites)
2. [Quick Start](#quick-start)
3. [Building Docker Images](#building-docker-images)
4. [Running Containers](#running-containers)
5. [Docker Compose](#docker-compose)
6. [Dependabot Docker Updates](#dependabot-docker-updates)
7. [Production Deployment](#production-deployment)
8. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Install Docker

**Windows**:
```powershell
# Download Docker Desktop from https://www.docker.com/products/docker-desktop
# Or use winget
winget install Docker.DockerDesktop
```

**macOS**:
```bash
# Download Docker Desktop from https://www.docker.com/products/docker-desktop
# Or use Homebrew
brew install --cask docker
```

**Linux**:
```bash
# Ubuntu/Debian
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add your user to docker group
sudo usermod -aG docker $USER
newgrp docker
```

### Verify Installation

```bash
docker --version
# Output: Docker version 24.0.0, build ...

docker compose version
# Output: Docker Compose version v2.20.0
```

---

## Quick Start

### Build and Run (Single Command)

```bash
# Build and run with Docker Compose
docker compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8001
```

---

## Building Docker Images

### 1. Basic Build

```bash
# Build the image
docker build -t ai-agent:latest .

# View the built image
docker images | grep ai-agent
```

**Output**:
```
REPOSITORY   TAG       IMAGE ID       CREATED         SIZE
ai-agent     latest    abc123def456   2 minutes ago   450MB
```

### 2. Build with Tags

```bash
# Build with version tag
docker build -t ai-agent:1.0.0 .

# Build with multiple tags
docker build -t ai-agent:latest -t ai-agent:1.0.0 .

# Build with custom name
docker build -t mycompany/ai-agent:latest .
```

### 3. Build with Build Arguments

```bash
# Pass build arguments
docker build \
  --build-arg PYTHON_VERSION=3.12 \
  --build-arg NODE_VERSION=20 \
  -t ai-agent:latest .
```

### 4. Build for Different Platforms

```bash
# Build for Linux (amd64)
docker build --platform linux/amd64 -t ai-agent:latest .

# Build for ARM (Apple Silicon)
docker build --platform linux/arm64 -t ai-agent:latest .

# Build for multiple platforms
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t ai-agent:latest .
```

### 5. Build with Cache

```bash
# Build with cache (faster)
docker build -t ai-agent:latest .

# Build without cache (clean build)
docker build --no-cache -t ai-agent:latest .

# Build with specific cache
docker build --cache-from ai-agent:latest -t ai-agent:latest .
```

### 6. View Build Progress

```bash
# Build with progress output
docker build --progress=plain -t ai-agent:latest .

# Build quietly
docker build -q -t ai-agent:latest .
```

---

## Running Containers

### 1. Basic Run

```bash
# Run the container
docker run -p 8001:8001 ai-agent:latest

# Run in detached mode (background)
docker run -d -p 8001:8001 ai-agent:latest

# Run with a name
docker run -d --name ai-agent-app -p 8001:8001 ai-agent:latest
```

### 2. Run with Environment Variables

```bash
# Pass environment variables
docker run -d \
  -p 8001:8001 \
  -e OPENAI_API_KEY=sk-... \
  -e GROQ_API_KEY=gsk_... \
  ai-agent:latest

# Use .env file
docker run -d \
  -p 8001:8001 \
  --env-file .env \
  ai-agent:latest
```

### 3. Run with Volume Mounts

```bash
# Mount local directory
docker run -d \
  -p 8001:8001 \
  -v $(pwd):/app \
  ai-agent:latest

# Mount specific files
docker run -d \
  -p 8001:8001 \
  -v $(pwd)/.env:/app/.env \
  ai-agent:latest
```

### 4. Run with Resource Limits

```bash
# Limit CPU and memory
docker run -d \
  -p 8001:8001 \
  --cpus="2" \
  --memory="2g" \
  ai-agent:latest

# Set memory reservation
docker run -d \
  -p 8001:8001 \
  --memory="2g" \
  --memory-reservation="1g" \
  ai-agent:latest
```

### 5. Run with Restart Policy

```bash
# Always restart
docker run -d \
  -p 8001:8001 \
  --restart=always \
  ai-agent:latest

# Restart on failure
docker run -d \
  -p 8001:8001 \
  --restart=on-failure:3 \
  ai-agent:latest
```

### 6. Interactive Mode

```bash
# Run with interactive shell
docker run -it ai-agent:latest /bin/bash

# Run specific command
docker run -it ai-agent:latest python agent.py

# Override entrypoint
docker run -it --entrypoint /bin/bash ai-agent:latest
```

---

## Docker Compose

### 1. Basic Docker Compose

**File**: `docker-compose.yml`

```yaml
version: '3.8'

services:
  ai-agent:
    build: .
    ports:
      - "8001:8001"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - GROQ_API_KEY=${GROQ_API_KEY}
    env_file:
      - .env
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
```

### 2. Docker Compose Commands

```bash
# Start services
docker compose up

# Start in detached mode
docker compose up -d

# Build and start
docker compose up --build

# Stop services
docker compose down

# Stop and remove volumes
docker compose down -v

# View logs
docker compose logs

# Follow logs
docker compose logs -f

# View logs for specific service
docker compose logs ai-agent

# Restart services
docker compose restart

# Scale services
docker compose up -d --scale ai-agent=3
```

### 3. Development Docker Compose

**File**: `docker-compose.dev.yml`

```yaml
version: '3.8'

services:
  ai-agent:
    build:
      context: .
      dockerfile: Dockerfile.dev
    ports:
      - "8001:8001"
      - "3000:3000"  # Frontend dev server
    volumes:
      - .:/app
      - /app/node_modules
      - /app/frontend/node_modules
    environment:
      - NODE_ENV=development
      - PYTHON_ENV=development
    env_file:
      - .env
    command: python server.py --reload
```

**Usage**:
```bash
# Use development compose file
docker compose -f docker-compose.dev.yml up

# Use both files (override)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up
```

---

## Dependabot Docker Updates

### How Dependabot Manages Docker Images

Dependabot automatically updates base images in your Dockerfile:

```dockerfile
# Dependabot will check these lines
FROM node:18-alpine AS frontend-builder
FROM python:3.11-slim
```

### What Dependabot Will Do

**Every Monday at 10:00 AM ET**, Dependabot will:

1. **Check Docker Hub** for new versions:
   - `node:18-alpine` → Check for `node:18.x-alpine` or `node:20-alpine`
   - `python:3.11-slim` → Check for `python:3.11.x-slim` or `python:3.12-slim`

2. **Create Pull Requests** for updates:
   ```
   PR #150: Bump node from 18-alpine to 18.20-alpine
   PR #151: Bump python from 3.11-slim to 3.11.9-slim
   ```

3. **Run CI Tests** automatically

4. **Auto-Merge** patch updates (e.g., `3.11.8` → `3.11.9`)

5. **Flag Major Updates** for manual review (e.g., `node:18` → `node:20`)

### Example Dependabot PR for Docker

```markdown
## Bump python from 3.11-slim to 3.11.9-slim

Updates the Python base image from 3.11-slim to 3.11.9-slim.

### Changes
- Security patches included
- Bug fixes
- No breaking changes

### CI Status
✅ All checks passed

### Auto-Merge Decision
✅ AUTO-MERGED (patch update)
```

### Dependabot Configuration for Docker

Already configured in `.github/dependabot.yml`:

```yaml
- package-ecosystem: "docker"
  directory: "/"
  schedule:
    interval: "weekly"
    day: "monday"
    time: "10:00"
  labels:
    - "dependencies"
    - "docker"
  ignore:
    # Don't auto-upgrade major versions
    - dependency-name: "python"
      update-types: ["version-update:semver-major"]
    - dependency-name: "node"
      update-types: ["version-update:semver-major"]
```

### Testing Docker Updates Locally

When Dependabot creates a Docker update PR:

```bash
# 1. Checkout the PR
gh pr checkout 150

# 2. Rebuild the image
docker build -t ai-agent:test .

# 3. Run tests
docker run ai-agent:test pytest tests/

# 4. Test the application
docker run -d -p 8001:8001 --env-file .env ai-agent:test

# 5. Verify it works
curl http://localhost:8001/health

# 6. If all good, merge the PR
gh pr merge 150 --squash
```

---

## Production Deployment

### 1. Build Production Image

```bash
# Build optimized production image
docker build \
  --target production \
  --build-arg BUILD_DATE=$(date -u +'%Y-%m-%dT%H:%M:%SZ') \
  --build-arg VERSION=1.0.0 \
  -t ai-agent:1.0.0 \
  -t ai-agent:latest .
```

### 2. Push to Registry

**Docker Hub**:
```bash
# Login
docker login

# Tag image
docker tag ai-agent:latest username/ai-agent:latest

# Push
docker push username/ai-agent:latest
docker push username/ai-agent:1.0.0
```

**GitHub Container Registry (ghcr.io)**:
```bash
# Login
echo $GITHUB_TOKEN | docker login ghcr.io -u USERNAME --password-stdin

# Tag image
docker tag ai-agent:latest ghcr.io/username/ai-agent:latest

# Push
docker push ghcr.io/username/ai-agent:latest
```

**AWS ECR**:
```bash
# Login
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  123456789012.dkr.ecr.us-east-1.amazonaws.com

# Tag image
docker tag ai-agent:latest \
  123456789012.dkr.ecr.us-east-1.amazonaws.com/ai-agent:latest

# Push
docker push 123456789012.dkr.ecr.us-east-1.amazonaws.com/ai-agent:latest
```

### 3. Production Docker Compose

**File**: `docker-compose.prod.yml`

```yaml
version: '3.8'

services:
  ai-agent:
    image: username/ai-agent:latest
    ports:
      - "8001:8001"
    environment:
      - NODE_ENV=production
      - PYTHON_ENV=production
    env_file:
      - .env.production
    restart: always
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - ai-agent
    restart: always
```

### 4. Deploy to Production

```bash
# Pull latest image
docker compose -f docker-compose.prod.yml pull

# Start services
docker compose -f docker-compose.prod.yml up -d

# Check status
docker compose -f docker-compose.prod.yml ps

# View logs
docker compose -f docker-compose.prod.yml logs -f
```

---

## Container Management

### View Running Containers

```bash
# List running containers
docker ps

# List all containers (including stopped)
docker ps -a

# Filter by name
docker ps --filter "name=ai-agent"
```

### Container Logs

```bash
# View logs
docker logs ai-agent-app

# Follow logs
docker logs -f ai-agent-app

# Last 100 lines
docker logs --tail 100 ai-agent-app

# Logs with timestamps
docker logs -t ai-agent-app
```

### Execute Commands in Container

```bash
# Run command in running container
docker exec ai-agent-app python --version

# Interactive shell
docker exec -it ai-agent-app /bin/bash

# Run as root
docker exec -u root -it ai-agent-app /bin/bash
```

### Stop and Remove Containers

```bash
# Stop container
docker stop ai-agent-app

# Stop with timeout
docker stop -t 30 ai-agent-app

# Remove container
docker rm ai-agent-app

# Force remove running container
docker rm -f ai-agent-app

# Remove all stopped containers
docker container prune
```

### Inspect Container

```bash
# View container details
docker inspect ai-agent-app

# View specific field
docker inspect -f '{{.State.Status}}' ai-agent-app

# View IP address
docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' ai-agent-app
```

---

## Image Management

### List Images

```bash
# List all images
docker images

# List with digests
docker images --digests

# Filter by name
docker images ai-agent
```

### Remove Images

```bash
# Remove image
docker rmi ai-agent:latest

# Force remove
docker rmi -f ai-agent:latest

# Remove unused images
docker image prune

# Remove all unused images
docker image prune -a
```

### Image Information

```bash
# View image history
docker history ai-agent:latest

# View image size
docker images ai-agent:latest --format "{{.Size}}"

# Scan for vulnerabilities
docker scan ai-agent:latest
```

---

## Troubleshooting

### Build Issues

**Problem**: Build fails with "no space left on device"

```bash
# Clean up Docker
docker system prune -a

# Remove unused volumes
docker volume prune

# Check disk usage
docker system df
```

**Problem**: Build is slow

```bash
# Use BuildKit (faster)
DOCKER_BUILDKIT=1 docker build -t ai-agent:latest .

# Use cache
docker build --cache-from ai-agent:latest -t ai-agent:latest .
```

**Problem**: Can't find Dockerfile

```bash
# Specify Dockerfile location
docker build -f Dockerfile -t ai-agent:latest .

# Build from different directory
docker build -f path/to/Dockerfile -t ai-agent:latest path/to/context
```

### Runtime Issues

**Problem**: Container exits immediately

```bash
# Check logs
docker logs ai-agent-app

# Run with interactive mode
docker run -it ai-agent:latest /bin/bash

# Check exit code
docker inspect -f '{{.State.ExitCode}}' ai-agent-app
```

**Problem**: Can't connect to container

```bash
# Check if container is running
docker ps

# Check port mapping
docker port ai-agent-app

# Check network
docker network inspect bridge
```

**Problem**: Permission denied

```bash
# Run as root
docker exec -u root -it ai-agent-app /bin/bash

# Fix permissions
docker exec -u root ai-agent-app chown -R appuser:appuser /app
```

### Network Issues

**Problem**: Container can't access internet

```bash
# Check DNS
docker exec ai-agent-app ping google.com

# Use host network
docker run --network host ai-agent:latest

# Check firewall
sudo ufw status
```

**Problem**: Containers can't communicate

```bash
# Create custom network
docker network create ai-agent-network

# Run containers on same network
docker run --network ai-agent-network ai-agent:latest
```

---

## Best Practices

### 1. Multi-Stage Builds ✅

```dockerfile
# Use multi-stage builds to reduce image size
FROM node:18-alpine AS builder
# ... build steps ...

FROM python:3.11-slim
COPY --from=builder /app/dist ./dist
```

### 2. Use Specific Tags ✅

```dockerfile
# ✅ Good - specific version
FROM python:3.11.9-slim

# ❌ Bad - latest tag
FROM python:latest
```

### 3. Minimize Layers

```dockerfile
# ✅ Good - combined RUN commands
RUN apt-get update && \
    apt-get install -y gcc && \
    rm -rf /var/lib/apt/lists/*

# ❌ Bad - multiple layers
RUN apt-get update
RUN apt-get install -y gcc
RUN rm -rf /var/lib/apt/lists/*
```

### 4. Use .dockerignore

```
# .dockerignore
node_modules
__pycache__
*.pyc
.git
.env
.vscode
```

### 5. Non-Root User ✅

```dockerfile
# Create and use non-root user
RUN useradd -m -u 1000 appuser
USER appuser
```

### 6. Health Checks ✅

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --retries=3 \
  CMD curl -f http://localhost:8001/health || exit 1
```

---

## Quick Reference

### Common Commands

```bash
# Build
docker build -t ai-agent:latest .

# Run
docker run -d -p 8001:8001 --env-file .env ai-agent:latest

# Logs
docker logs -f ai-agent-app

# Stop
docker stop ai-agent-app

# Remove
docker rm ai-agent-app

# Clean up
docker system prune -a
```

### Docker Compose Commands

```bash
# Start
docker compose up -d

# Stop
docker compose down

# Logs
docker compose logs -f

# Rebuild
docker compose up --build

# Scale
docker compose up -d --scale ai-agent=3
```

---

## Next Steps

1. ✅ Build your Docker image
2. ✅ Test locally with Docker Compose
3. ✅ Push to Dependabot (already configured)
4. ✅ Deploy to production
5. ✅ Monitor Dependabot PRs for Docker updates

**Dependabot will automatically keep your Docker images up to date!** 🐳

---

**Last Updated**: 2026-05-07  
**Maintained by**: DevOps Team
