# 🐳 Docker Quick Start

## Build and Run in 3 Commands

### Windows (PowerShell)

```powershell
# 1. Build the image
.\build-docker.ps1 -Action build

# 2. Test the image
.\build-docker.ps1 -Action test

# 3. Run the container
.\build-docker.ps1 -Action run
```

### Linux/Mac (Bash)

```bash
# Make script executable
chmod +x build-docker.sh

# 1. Build the image
./build-docker.sh build

# 2. Test the image
./build-docker.sh test

# 3. Run the container
./build-docker.sh run
```

### Using Docker Directly

```bash
# 1. Build
docker build -t ai-agent:latest .

# 2. Run
docker run -d -p 8001:8001 --env-file .env ai-agent:latest

# 3. Check logs
docker logs -f ai-agent-app
```

---

## Access Your Application

Once running, access at:
- **Backend API**: http://localhost:8001
- **Health Check**: http://localhost:8001/health

---

## How Dependabot Updates Docker Images

### What Dependabot Monitors

Your `Dockerfile` contains:
```dockerfile
FROM node:18-alpine AS frontend-builder
FROM python:3.11-slim
```

### Automatic Updates

**Every Monday at 10:00 AM ET**, Dependabot will:

1. **Check for updates**:
   - `node:18-alpine` → `node:18.20-alpine` (patch)
   - `python:3.11-slim` → `python:3.11.9-slim` (patch)

2. **Create Pull Requests**:
   ```
   PR #200: Bump node from 18-alpine to 18.20-alpine
   PR #201: Bump python from 3.11-slim to 3.11.9-slim
   ```

3. **Run CI Tests** automatically

4. **Auto-Merge** patch updates (e.g., `3.11.8` → `3.11.9`)

5. **Flag Major Updates** for manual review (e.g., `node:18` → `node:20`)

### Example Dependabot PR

```markdown
## Bump python from 3.11-slim to 3.11.9-slim

Updates the Python base image from 3.11-slim to 3.11.9-slim.

### Changes
- Security patches
- Bug fixes
- No breaking changes

### CI Status
✅ All checks passed

### Auto-Merge Decision
✅ AUTO-MERGED (patch update)
```

---

## Common Commands

### Build Commands

```bash
# Basic build
docker build -t ai-agent:latest .

# Build without cache
docker build --no-cache -t ai-agent:latest .

# Build with specific tag
docker build -t ai-agent:v1.0.0 .
```

### Run Commands

```bash
# Run with environment file
docker run -d -p 8001:8001 --env-file .env ai-agent:latest

# Run with specific environment variables
docker run -d -p 8001:8001 \
  -e OPENAI_API_KEY=sk-... \
  -e GROQ_API_KEY=gsk_... \
  ai-agent:latest

# Run with volume mount (development)
docker run -d -p 8001:8001 -v $(pwd):/app ai-agent:latest
```

### Management Commands

```bash
# View running containers
docker ps

# View logs
docker logs -f ai-agent-app

# Stop container
docker stop ai-agent-app

# Remove container
docker rm ai-agent-app

# Shell access
docker exec -it ai-agent-app /bin/bash
```

### Docker Compose

```bash
# Start all services
docker compose up -d

# View logs
docker compose logs -f

# Stop all services
docker compose down

# Rebuild and start
docker compose up --build
```

---

## Troubleshooting

### Build Fails

```bash
# Clean Docker cache
docker system prune -a

# Rebuild without cache
docker build --no-cache -t ai-agent:latest .
```

### Container Won't Start

```bash
# Check logs
docker logs ai-agent-app

# Check if port is in use
netstat -ano | findstr :8001  # Windows
lsof -i :8001                 # Linux/Mac
```

### Can't Access Application

```bash
# Check if container is running
docker ps

# Check container IP
docker inspect ai-agent-app | grep IPAddress

# Test from inside container
docker exec ai-agent-app curl http://localhost:8001/health
```

---

## Next Steps

1. ✅ Build your Docker image
2. ✅ Test locally
3. ✅ Push to GitHub (Dependabot will monitor)
4. ✅ Deploy to production

**Dependabot will automatically keep your Docker images updated!** 🐳

---

## Full Documentation

For complete Docker documentation, see:
- **Build Guide**: `DOCKER_BUILD_GUIDE.md`
- **Deployment**: `DEPLOYMENT.md`
- **Docker Compose**: `docker-compose.yml`

---

**Last Updated**: 2026-05-07
