# Docker Deployment Guide

## 🐳 Docker Setup

This project includes Docker configuration for easy deployment and development.

---

## 📦 Files Overview

| File | Purpose |
|------|---------|
| `Dockerfile` | Production-optimized multi-stage build |
| `Dockerfile.dev` | Development with hot-reload support |
| `docker-compose.yml` | Production deployment |
| `docker-compose.dev.yml` | Development environment |
| `.dockerignore` | Files to exclude from Docker build |

---

## 🚀 Quick Start

### Production Deployment

```bash
# 1. Build and start the container
docker-compose up -d

# 2. View logs
docker-compose logs -f

# 3. Stop the container
docker-compose down
```

The application will be available at:
- **Frontend + Backend**: http://localhost:8001

### Development Mode

```bash
# 1. Start development environment
docker-compose -f docker-compose.dev.yml up

# 2. Access services
# Backend: http://localhost:8001
# Frontend: http://localhost:5173

# 3. Stop development environment
docker-compose -f docker-compose.dev.yml down
```

---

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
```

### Port Configuration

Default ports:
- **Backend**: 8001
- **Frontend (dev)**: 5173

To change ports, edit `docker-compose.yml`:

```yaml
ports:
  - "YOUR_PORT:8001"  # Change YOUR_PORT
```

---

## 📋 Docker Commands

### Build Commands

```bash
# Build production image
docker build -t ai-agent:latest .

# Build development image
docker build -f Dockerfile.dev -t ai-agent:dev .

# Build with no cache
docker build --no-cache -t ai-agent:latest .
```

### Run Commands

```bash
# Run production container
docker run -d \
  --name ai-agent \
  -p 8001:8001 \
  --env-file .env \
  ai-agent:latest

# Run with interactive terminal
docker run -it \
  --name ai-agent \
  -p 8001:8001 \
  --env-file .env \
  ai-agent:latest

# Run development container with volume mounts
docker run -d \
  --name ai-agent-dev \
  -p 8001:8001 \
  -v $(pwd):/app \
  --env-file .env \
  ai-agent:dev
```

### Management Commands

```bash
# View running containers
docker ps

# View all containers
docker ps -a

# View logs
docker logs ai-agent
docker logs -f ai-agent  # Follow logs

# Stop container
docker stop ai-agent

# Start container
docker start ai-agent

# Restart container
docker restart ai-agent

# Remove container
docker rm ai-agent

# Remove image
docker rmi ai-agent:latest

# Execute command in running container
docker exec -it ai-agent bash
docker exec -it ai-agent python main.py
```

### Docker Compose Commands

```bash
# Start services
docker-compose up
docker-compose up -d  # Detached mode

# Stop services
docker-compose stop

# Stop and remove containers
docker-compose down

# View logs
docker-compose logs
docker-compose logs -f ai-agent

# Rebuild services
docker-compose build
docker-compose up --build

# Scale services (if needed)
docker-compose up --scale ai-agent=3

# View service status
docker-compose ps
```

---

## 🔍 Troubleshooting

### Container won't start

```bash
# Check logs
docker logs ai-agent

# Check if port is already in use
netstat -an | grep 8001  # Linux/Mac
netstat -an | findstr 8001  # Windows

# Remove and recreate
docker-compose down
docker-compose up --build
```

### Environment variables not loading

```bash
# Verify .env file exists
ls -la .env

# Check environment variables in container
docker exec ai-agent env

# Manually pass environment variables
docker run -e GROQ_API_KEY=your_key ai-agent:latest
```

### Permission issues

```bash
# Run as root (not recommended for production)
docker run --user root ai-agent:latest

# Fix file permissions
sudo chown -R $USER:$USER .
```

### Out of disk space

```bash
# Remove unused images
docker image prune

# Remove unused containers
docker container prune

# Remove everything unused
docker system prune -a
```

---

## 🏗️ Multi-Stage Build Explanation

The production `Dockerfile` uses multi-stage builds:

1. **Stage 1 (frontend-builder)**: Builds the React frontend
   - Uses Node.js Alpine image
   - Installs dependencies
   - Builds production bundle

2. **Stage 2 (python backend)**: Final production image
   - Uses Python slim image
   - Installs Python dependencies
   - Copies built frontend from Stage 1
   - Creates non-root user for security
   - Sets up health check

**Benefits**:
- Smaller final image size (~200MB vs ~1GB)
- No Node.js in production image
- Better security (non-root user)
- Faster deployment

---

## 🔒 Security Best Practices

### 1. Non-root User
The production Dockerfile creates and uses a non-root user:

```dockerfile
RUN useradd -m -u 1000 appuser
USER appuser
```

### 2. Minimal Base Image
Uses `python:3.11-slim` instead of full Python image.

### 3. No Secrets in Image
Never include `.env` in the image. Use:
- `--env-file` flag
- Docker secrets
- Environment variables at runtime

### 4. Health Checks
Built-in health check monitors application status:

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s \
    CMD python -c "import requests; requests.get('http://localhost:8001/health')"
```

---

## 📊 Image Size Optimization

### Current Sizes
- **Production**: ~200MB
- **Development**: ~800MB

### Optimization Tips

1. **Use Alpine images** (where possible)
2. **Multi-stage builds** (already implemented)
3. **Clean up in same layer**:
   ```dockerfile
   RUN apt-get update && apt-get install -y package \
       && rm -rf /var/lib/apt/lists/*
   ```
4. **Use .dockerignore** (already configured)

---

## 🌐 Deployment Options

### 1. Docker Hub

```bash
# Tag image
docker tag ai-agent:latest yourusername/ai-agent:latest

# Push to Docker Hub
docker push yourusername/ai-agent:latest

# Pull and run on any server
docker pull yourusername/ai-agent:latest
docker run -d -p 8001:8001 --env-file .env yourusername/ai-agent:latest
```

### 2. GitHub Container Registry (GHCR)

Automatically handled by GitHub Actions (see `.github/workflows/docker-publish.yml`)

```bash
# Pull from GHCR
docker pull ghcr.io/yourusername/axgents:latest

# Run
docker run -d -p 8001:8001 --env-file .env ghcr.io/yourusername/axgents:latest
```

### 3. AWS ECS

```bash
# Tag for ECR
docker tag ai-agent:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-agent:latest

# Push to ECR
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-agent:latest
```

### 4. Google Cloud Run

```bash
# Tag for GCR
docker tag ai-agent:latest gcr.io/project-id/ai-agent:latest

# Push to GCR
docker push gcr.io/project-id/ai-agent:latest

# Deploy to Cloud Run
gcloud run deploy ai-agent --image gcr.io/project-id/ai-agent:latest
```

### 5. Azure Container Instances

```bash
# Tag for ACR
docker tag ai-agent:latest myregistry.azurecr.io/ai-agent:latest

# Push to ACR
docker push myregistry.azurecr.io/ai-agent:latest
```

---

## 🧪 Testing Docker Build

```bash
# Build and test locally
docker build -t ai-agent:test .

# Run with test environment
docker run -it --rm \
  -p 8001:8001 \
  -e GROQ_API_KEY=test_key \
  ai-agent:test

# Test health endpoint
curl http://localhost:8001/health
```

---

## 📝 Notes

- The production image serves both frontend and backend from port 8001
- Development mode runs frontend and backend separately for hot-reload
- Always use `.env` file for secrets, never commit it
- Health checks ensure container restarts if application fails
- Multi-stage build keeps production image small and secure

---

## 🆘 Support

For issues:
1. Check logs: `docker logs ai-agent`
2. Verify environment: `docker exec ai-agent env`
3. Test health: `curl http://localhost:8001/health`
4. Rebuild: `docker-compose up --build`

