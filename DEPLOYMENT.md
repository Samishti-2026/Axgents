# 🚀 Deployment Guide

Complete guide for deploying the LangChain AI Agent to various platforms.

---

## 📋 Table of Contents

1. [Docker Deployment](#docker-deployment)
2. [GitHub Actions CI/CD](#github-actions-cicd)
3. [Cloud Platforms](#cloud-platforms)
4. [Manual Deployment](#manual-deployment)

---

## 🐳 Docker Deployment

### Quick Start

```bash
# 1. Clone repository
git clone https://github.com/Samishti-2026/Axgents.git
cd Axgents

# 2. Create .env file
cp .env.example .env
# Edit .env and add your GROQ_API_KEY

# 3. Run with Docker Compose
docker-compose up -d

# 4. Access application
open http://localhost:8001
```

### Production Deployment

```bash
# Build production image
docker build -t ai-agent:prod .

# Run production container
docker run -d \
  --name ai-agent \
  -p 8001:8001 \
  --env-file .env \
  --restart unless-stopped \
  ai-agent:prod
```

### Development Mode

```bash
# Run development environment
docker-compose -f docker-compose.dev.yml up

# Backend: http://localhost:8001
# Frontend: http://localhost:5173
```

**See [DOCKER.md](DOCKER.md) for detailed Docker documentation.**

---

## 🔄 GitHub Actions CI/CD

### Automatic Deployment

Every push to `main` branch automatically:
1. ✅ Runs tests
2. ✅ Builds Docker image
3. ✅ Scans for vulnerabilities
4. ✅ Pushes to GitHub Container Registry
5. ✅ Deploys (if configured)

### Setup

1. **Enable GitHub Actions** (enabled by default)

2. **Add secrets** in Settings → Secrets:
   - `GROQ_API_KEY` - Your Groq API key

3. **Configure deployment** in `.github/workflows/ci-cd.yml`

**See [GITHUB_ACTIONS.md](GITHUB_ACTIONS.md) for detailed CI/CD documentation.**

---

## ☁️ Cloud Platforms

### 1. AWS ECS (Elastic Container Service)

```bash
# 1. Create ECR repository
aws ecr create-repository --repository-name ai-agent

# 2. Login to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  123456789.dkr.ecr.us-east-1.amazonaws.com

# 3. Tag and push image
docker tag ai-agent:latest 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-agent:latest
docker push 123456789.dkr.ecr.us-east-1.amazonaws.com/ai-agent:latest

# 4. Create ECS task definition and service
aws ecs create-service \
  --cluster my-cluster \
  --service-name ai-agent \
  --task-definition ai-agent:1 \
  --desired-count 1
```

**Environment Variables:**
- Set in ECS task definition
- Use AWS Secrets Manager for sensitive data

---

### 2. Google Cloud Run

```bash
# 1. Build and push to GCR
gcloud builds submit --tag gcr.io/PROJECT_ID/ai-agent

# 2. Deploy to Cloud Run
gcloud run deploy ai-agent \
  --image gcr.io/PROJECT_ID/ai-agent \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GROQ_API_KEY=your_key

# 3. Get service URL
gcloud run services describe ai-agent --region us-central1
```

**Features:**
- Auto-scaling (0 to N instances)
- Pay per request
- HTTPS by default
- Custom domains supported

---

### 3. Azure Container Instances

```bash
# 1. Create resource group
az group create --name ai-agent-rg --location eastus

# 2. Create container registry
az acr create --resource-group ai-agent-rg \
  --name aiagentregistry --sku Basic

# 3. Push image
az acr login --name aiagentregistry
docker tag ai-agent:latest aiagentregistry.azurecr.io/ai-agent:latest
docker push aiagentregistry.azurecr.io/ai-agent:latest

# 4. Deploy container
az container create \
  --resource-group ai-agent-rg \
  --name ai-agent \
  --image aiagentregistry.azurecr.io/ai-agent:latest \
  --dns-name-label ai-agent-unique \
  --ports 8001 \
  --environment-variables GROQ_API_KEY=your_key
```

---

### 4. DigitalOcean App Platform

```bash
# 1. Install doctl CLI
brew install doctl  # macOS

# 2. Authenticate
doctl auth init

# 3. Create app from Docker image
doctl apps create --spec app-spec.yaml
```

**app-spec.yaml:**
```yaml
name: ai-agent
services:
  - name: web
    github:
      repo: Samishti-2026/Axgents
      branch: main
      deploy_on_push: true
    dockerfile_path: Dockerfile
    http_port: 8001
    instance_count: 1
    instance_size_slug: basic-xxs
    envs:
      - key: GROQ_API_KEY
        value: your_key
        type: SECRET
```

---

### 5. Heroku

```bash
# 1. Install Heroku CLI
brew install heroku/brew/heroku  # macOS

# 2. Login
heroku login

# 3. Create app
heroku create ai-agent-app

# 4. Set environment variables
heroku config:set GROQ_API_KEY=your_key

# 5. Deploy
git push heroku main
```

**heroku.yml:**
```yaml
build:
  docker:
    web: Dockerfile
run:
  web: python server.py
```

---

### 6. Railway

1. Go to [railway.app](https://railway.app)
2. Click "New Project"
3. Select "Deploy from GitHub repo"
4. Choose your repository
5. Add environment variables:
   - `GROQ_API_KEY`
6. Railway auto-detects Dockerfile and deploys

**Features:**
- Free tier available
- Auto-deploy on push
- Custom domains
- Built-in monitoring

---

### 7. Render

1. Go to [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect GitHub repository
4. Configure:
   - **Environment**: Docker
   - **Dockerfile Path**: `Dockerfile`
   - **Port**: 8001
5. Add environment variables
6. Click "Create Web Service"

---

### 8. Fly.io

```bash
# 1. Install flyctl
curl -L https://fly.io/install.sh | sh

# 2. Login
flyctl auth login

# 3. Launch app
flyctl launch

# 4. Set secrets
flyctl secrets set GROQ_API_KEY=your_key

# 5. Deploy
flyctl deploy
```

**fly.toml:**
```toml
app = "ai-agent"

[build]
  dockerfile = "Dockerfile"

[[services]]
  internal_port = 8001
  protocol = "tcp"

  [[services.ports]]
    handlers = ["http"]
    port = 80

  [[services.ports]]
    handlers = ["tls", "http"]
    port = 443
```

---

## 🖥️ Manual Deployment

### VPS / Dedicated Server

```bash
# 1. SSH into server
ssh user@your-server.com

# 2. Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# 3. Clone repository
git clone https://github.com/Samishti-2026/Axgents.git
cd Axgents

# 4. Create .env file
nano .env
# Add GROQ_API_KEY=your_key

# 5. Run with Docker Compose
docker-compose up -d

# 6. Setup reverse proxy (nginx)
sudo apt install nginx
sudo nano /etc/nginx/sites-available/ai-agent
```

**nginx configuration:**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/ai-agent /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# Setup SSL with Let's Encrypt
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

---

## 🔒 Security Checklist

- [ ] Use HTTPS in production
- [ ] Set strong secrets
- [ ] Enable firewall
- [ ] Use non-root user in Docker
- [ ] Keep dependencies updated
- [ ] Enable security scanning
- [ ] Use environment variables for secrets
- [ ] Implement rate limiting
- [ ] Enable CORS properly
- [ ] Monitor logs

---

## 📊 Monitoring

### Health Check Endpoint

```bash
curl http://your-domain.com/health
```

### Docker Logs

```bash
docker logs -f ai-agent
```

### Resource Usage

```bash
docker stats ai-agent
```

---

## 🔄 Updates

### Update Docker Container

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker-compose up -d --build
```

### Zero-Downtime Updates

```bash
# Build new image
docker build -t ai-agent:new .

# Start new container
docker run -d --name ai-agent-new -p 8002:8001 ai-agent:new

# Test new container
curl http://localhost:8002/health

# Switch traffic (update nginx/load balancer)
# Stop old container
docker stop ai-agent
docker rm ai-agent

# Rename new container
docker rename ai-agent-new ai-agent
```

---

## 🆘 Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs ai-agent

# Check if port is in use
netstat -tulpn | grep 8001

# Restart container
docker restart ai-agent
```

### Application Errors

```bash
# Check environment variables
docker exec ai-agent env

# Check Python errors
docker exec -it ai-agent python -c "import agent"

# Access container shell
docker exec -it ai-agent bash
```

### Performance Issues

```bash
# Check resource usage
docker stats

# Increase container resources
docker run -m 2g --cpus 2 ai-agent:latest
```

---

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [GitHub Actions](https://docs.github.com/en/actions)
- [AWS ECS Guide](https://docs.aws.amazon.com/ecs/)
- [Google Cloud Run](https://cloud.google.com/run/docs)
- [Azure Container Instances](https://docs.microsoft.com/en-us/azure/container-instances/)

---

## 🎯 Recommended Platforms

| Platform | Best For | Free Tier | Difficulty |
|----------|----------|-----------|------------|
| **Railway** | Quick deployment | Yes | Easy |
| **Render** | Simple apps | Yes | Easy |
| **Fly.io** | Global deployment | Yes | Medium |
| **Google Cloud Run** | Auto-scaling | Yes | Medium |
| **AWS ECS** | Enterprise | No | Hard |
| **DigitalOcean** | Full control | No | Medium |

---

**Choose based on your needs:**
- **Beginners**: Railway or Render
- **Free hosting**: Fly.io or Google Cloud Run
- **Production**: AWS ECS or Google Cloud Run
- **Full control**: VPS with Docker

