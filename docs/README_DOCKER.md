# 🐳 Docker Quick Reference - Axgent AI Agent

## 🚀 Quick Start (30 seconds)

```bash
# 1. Build the image
docker build -t axgent:latest .

# 2. Run the container
docker run -d -p 8001:8001 --name axgent-app \
  -e GROQ_API_KEY=your_api_key_here \
  axgent:latest

# 3. Open in browser
# http://localhost:8001
```

## ✅ Current Status

**Container:** `axgent-app` (318f4a358827)  
**Status:** Up and running (healthy) ✅  
**Port:** 8001  
**Health:** http://localhost:8001/health  

## 🎯 Common Commands

### Container Management
```bash
# Start container
docker start axgent-app

# Stop container
docker stop axgent-app

# Restart container
docker restart axgent-app

# View logs
docker logs axgent-app

# Follow logs (live)
docker logs -f axgent-app

# Check status
docker ps --filter name=axgent-app

# Remove container
docker stop axgent-app && docker rm axgent-app
```

### Image Management
```bash
# List images
docker images axgent

# Remove image
docker rmi axgent:latest

# Build without cache
docker build --no-cache -t axgent:latest .

# Tag image
docker tag axgent:latest axgent:v1.0.0
```

### Debugging
```bash
# Access container shell
docker exec -it axgent-app /bin/bash

# Check environment variables
docker exec axgent-app env

# Check running processes
docker exec axgent-app ps aux

# View container details
docker inspect axgent-app
```

## 🔧 Configuration

### Environment Variables
- `GROQ_API_KEY` - **Required** - Your Groq API key
- `GROQ_MODEL` - Optional - Model name (default: llama-3.3-70b-versatile)

### Ports
- `8001` - Main application port (frontend + API)

### Volumes (Optional)
```bash
# Persist data
docker run -d -p 8001:8001 \
  -v axgent-data:/app/data \
  -e GROQ_API_KEY=your_key \
  axgent:latest
```

## 🚀 CI/CD Pipeline

### Automated Pipeline
```powershell
# PowerShell
.\run-docker-cicd.ps1
```

```cmd
# Command Prompt
run-cicd.bat
```

### Manual Pipeline Steps
```bash
# 1. Clean
docker stop axgent-app 2>nul
docker rm axgent-app 2>nul

# 2. Build
docker build -t axgent:latest .

# 3. Run
docker run -d -p 8001:8001 --name axgent-app \
  -e GROQ_API_KEY=your_key \
  axgent:latest

# 4. Health Check
curl http://localhost:8001/health

# 5. Test
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What is 2+2?"}'
```

## 🐳 Docker Compose

### Development
```bash
docker-compose -f docker-compose.dev.yml up
```

### Local Testing
```bash
docker-compose -f docker-compose.local.yml up
```

### Production
```bash
docker-compose up -d
```

## 📊 Health & Monitoring

### Health Check
```bash
curl http://localhost:8001/health
# Expected: {"status":"ok","model":"llama-3.3-70b-versatile"}
```

### Container Stats
```bash
docker stats axgent-app
```

### Resource Usage
```bash
docker system df
```

## 🔍 Troubleshooting

### Container Won't Start
```bash
# Check logs
docker logs axgent-app

# Check if port is in use
netstat -ano | findstr :8001

# Try different port
docker run -d -p 8002:8001 --name axgent-app ...
```

### Build Fails
```bash
# Clean build
docker build --no-cache -t axgent:latest .

# Check Docker daemon
docker info

# Check disk space
docker system df
```

### Application Errors
```bash
# Check environment
docker exec axgent-app env | grep GROQ

# Check files
docker exec axgent-app ls -la /app

# Access shell
docker exec -it axgent-app /bin/bash
```

### Port Already in Use
```bash
# Windows: Find process
netstat -ano | findstr :8001

# Kill process (replace PID)
taskkill /PID <PID> /F

# Or use different port
docker run -d -p 8002:8001 ...
```

## 📁 Important Files

### Docker Files
- `Dockerfile` - Multi-stage build configuration
- `.dockerignore` - Build context optimization
- `docker-compose.yml` - Production setup
- `docker-compose.local.yml` - Local development
- `docker-compose.dev.yml` - Development with hot reload

### Scripts
- `run-docker-cicd.ps1` - Automated CI/CD pipeline
- `run-cicd.bat` - Windows batch launcher
- `build-fresh.ps1` - Clean build script
- `scripts/local-cicd.ps1` - Full pipeline implementation

### Documentation
- `DOCKER_CICD_COMPLETE.md` - Complete implementation guide
- `DOCKER_BUILD_SUCCESS.md` - Build success details
- `docs/DOCKER_CICD_LOCAL.md` - Detailed CI/CD documentation
- `DOCKER_DESKTOP_QUICKSTART.md` - Quick start guide

## 🎯 Testing

### Health Check
```bash
curl http://localhost:8001/health
```

### Chat Test
```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"What is 25 * 4?"}'
```

### Calculator Tool
```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Calculate 123 + 456"}'
```

### Web Search Tool
```bash
curl -X POST http://localhost:8001/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Search for latest AI news"}'
```

## 🔐 Security

### Best Practices
- ✅ Non-root user (appuser:1000)
- ✅ Multi-stage build (minimal attack surface)
- ✅ No secrets in image
- ✅ Environment variable injection
- ✅ Health checks configured
- ✅ Slim base images

### Security Scan
```bash
# Install Trivy
# https://github.com/aquasecurity/trivy

# Scan image
trivy image axgent:latest
```

## 📦 Registry

### Docker Hub
```bash
# Login
docker login

# Tag
docker tag axgent:latest username/axgent:latest

# Push
docker push username/axgent:latest

# Pull
docker pull username/axgent:latest
```

### Private Registry
```bash
# Tag
docker tag axgent:latest registry.example.com/axgent:latest

# Push
docker push registry.example.com/axgent:latest
```

## 🌐 Access Points

### Local Development
- **Frontend:** http://localhost:8001
- **Health Check:** http://localhost:8001/health
- **Chat API:** http://localhost:8001/chat
- **Clear History:** http://localhost:8001/clear

### Production
- Configure reverse proxy (nginx)
- Enable HTTPS with SSL certificates
- Set up domain name
- Configure firewall rules

## 📈 Performance

### Build Times
- **First Build:** ~11.6 seconds
- **Cached Build:** ~2.6 seconds

### Runtime
- **Startup Time:** ~3 seconds
- **Memory Usage:** ~200 MB (idle)
- **CPU Usage:** <5% (idle)
- **Response Time:** <100ms

## 🎓 Learn More

### Documentation
- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose](https://docs.docker.com/compose/)
- [Multi-stage Builds](https://docs.docker.com/build/building/multi-stage/)
- [Best Practices](https://docs.docker.com/develop/dev-best-practices/)

### Project Documentation
- `docs/DOCKER_CICD_LOCAL.md` - Complete CI/CD guide
- `DOCKER_CICD_COMPLETE.md` - Implementation summary
- `DOCKER_BUILD_SUCCESS.md` - Build details

## 🆘 Support

### Issues
- Check logs: `docker logs axgent-app`
- Check status: `docker ps -a`
- Check resources: `docker stats axgent-app`

### Common Solutions
1. **Port in use:** Use different port or kill process
2. **Build fails:** Clean build with `--no-cache`
3. **Container stops:** Check logs for errors
4. **API key issues:** Verify environment variable

## ✅ Checklist

### Before Running
- [ ] Docker Desktop installed and running
- [ ] GROQ API key available
- [ ] Port 8001 available
- [ ] Sufficient disk space

### After Running
- [ ] Container status: healthy
- [ ] Health check: passing
- [ ] Chat endpoint: working
- [ ] No errors in logs

---

**Quick Links:**
- 🏠 [Main README](README.md)
- 📚 [Complete CI/CD Guide](DOCKER_CICD_COMPLETE.md)
- 🚀 [Quick Start](DOCKER_DESKTOP_QUICKSTART.md)
- 📖 [Detailed Documentation](docs/DOCKER_CICD_LOCAL.md)

**Status:** ✅ Operational  
**Container:** axgent-app  
**Port:** 8001  
**Health:** http://localhost:8001/health
