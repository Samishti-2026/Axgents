# GitHub Actions CI/CD Guide

## 🚀 Overview

This project includes automated CI/CD pipelines using GitHub Actions for testing, building, and deploying your AI agent.

---

## 📋 Workflows

### 1. CI/CD Pipeline (`ci-cd.yml`)

**Triggers:**
- Push to `main` or `develop` branches
- Pull requests to `main` or `develop`
- Manual workflow dispatch

**Jobs:**

#### 🧪 Test Backend
- Sets up Python 3.11
- Installs dependencies
- Runs linting (flake8)
- Runs tests with coverage
- Uploads coverage to Codecov

#### 🎨 Test Frontend
- Sets up Node.js 18
- Installs dependencies
- Lints frontend code
- Builds production bundle
- Uploads build artifacts

#### 🐳 Build Docker
- Builds multi-platform Docker image (amd64, arm64)
- Pushes to GitHub Container Registry (GHCR)
- Only runs on `main` branch pushes
- Uses build cache for faster builds

#### 🔒 Security Scan
- Scans Docker image for vulnerabilities
- Uses Trivy scanner
- Uploads results to GitHub Security tab

#### 🚢 Deploy
- Placeholder for deployment
- Customize for your deployment target
- Only runs after successful build and security scan

---

### 2. Docker Publish (`docker-publish.yml`)

**Triggers:**
- New release published
- Manual workflow dispatch

**Features:**
- Multi-platform builds (amd64, arm64)
- Semantic versioning tags
- Attestation for supply chain security
- Pushes to GitHub Container Registry

---

## 🔧 Setup Instructions

### 1. Enable GitHub Actions

GitHub Actions is enabled by default. The workflows will run automatically on push/PR.

### 2. Configure Secrets

Go to **Settings → Secrets and variables → Actions** and add:

| Secret | Description | Required |
|--------|-------------|----------|
| `GROQ_API_KEY` | Your Groq API key | For deployment |
| `CODECOV_TOKEN` | Codecov upload token | Optional |

### 3. Enable GitHub Container Registry

1. Go to **Settings → Actions → General**
2. Under "Workflow permissions", select:
   - ✅ Read and write permissions
   - ✅ Allow GitHub Actions to create and approve pull requests

### 4. Enable GitHub Security

1. Go to **Settings → Code security and analysis**
2. Enable:
   - ✅ Dependency graph
   - ✅ Dependabot alerts
   - ✅ Code scanning

---

## 📊 Workflow Status Badges

Add these badges to your README.md:

```markdown
![CI/CD](https://github.com/Samishti-2026/Axgents/workflows/CI/CD%20Pipeline/badge.svg)
![Docker](https://github.com/Samishti-2026/Axgents/workflows/Docker%20Build%20and%20Publish/badge.svg)
```

---

## 🎯 Usage Examples

### Automatic Deployment on Push

```bash
# Make changes
git add .
git commit -m "feat: add new feature"
git push origin main

# GitHub Actions will automatically:
# 1. Run tests
# 2. Build Docker image
# 3. Scan for vulnerabilities
# 4. Deploy (if configured)
```

### Manual Docker Build

1. Go to **Actions** tab
2. Select "Docker Build and Publish"
3. Click "Run workflow"
4. Enter tag name (e.g., `v1.0.0`)
5. Click "Run workflow"

### Create a Release

```bash
# Tag a release
git tag -a v1.0.0 -m "Release version 1.0.0"
git push origin v1.0.0

# Or create release via GitHub UI:
# Releases → Draft a new release → Create release
```

This will automatically:
- Build Docker image
- Tag with version number
- Push to GHCR
- Create attestation

---

## 🐳 Using Published Docker Images

### Pull from GitHub Container Registry

```bash
# Pull latest
docker pull ghcr.io/samishti-2026/axgents:latest

# Pull specific version
docker pull ghcr.io/samishti-2026/axgents:v1.0.0

# Run the image
docker run -d \
  -p 8001:8001 \
  -e GROQ_API_KEY=your_key \
  ghcr.io/samishti-2026/axgents:latest
```

### Make Image Public

1. Go to **Packages** (on your profile)
2. Select your package
3. **Package settings** → Change visibility to **Public**

---

## 🔄 Customizing Workflows

### Add Deployment Target

Edit `.github/workflows/ci-cd.yml`, replace the `deploy` job:

#### Deploy to AWS ECS

```yaml
deploy:
  name: Deploy to AWS ECS
  runs-on: ubuntu-latest
  needs: [build-docker, security-scan]
  
  steps:
    - name: Configure AWS credentials
      uses: aws-actions/configure-aws-credentials@v4
      with:
        aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
        aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        aws-region: us-east-1

    - name: Deploy to ECS
      run: |
        aws ecs update-service \
          --cluster my-cluster \
          --service my-service \
          --force-new-deployment
```

#### Deploy to Google Cloud Run

```yaml
deploy:
  name: Deploy to Cloud Run
  runs-on: ubuntu-latest
  needs: [build-docker, security-scan]
  
  steps:
    - name: Authenticate to Google Cloud
      uses: google-github-actions/auth@v2
      with:
        credentials_json: ${{ secrets.GCP_SA_KEY }}

    - name: Deploy to Cloud Run
      uses: google-github-actions/deploy-cloudrun@v2
      with:
        service: ai-agent
        image: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
        region: us-central1
```

#### Deploy to Azure Container Apps

```yaml
deploy:
  name: Deploy to Azure
  runs-on: ubuntu-latest
  needs: [build-docker, security-scan]
  
  steps:
    - name: Azure Login
      uses: azure/login@v1
      with:
        creds: ${{ secrets.AZURE_CREDENTIALS }}

    - name: Deploy to Container Apps
      uses: azure/container-apps-deploy-action@v1
      with:
        containerAppName: ai-agent
        resourceGroup: my-resource-group
        imageToDeploy: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
```

#### Deploy via SSH

```yaml
deploy:
  name: Deploy to Server
  runs-on: ubuntu-latest
  needs: [build-docker, security-scan]
  
  steps:
    - name: Deploy via SSH
      uses: appleboy/ssh-action@v1.0.0
      with:
        host: ${{ secrets.SERVER_HOST }}
        username: ${{ secrets.SERVER_USER }}
        key: ${{ secrets.SSH_PRIVATE_KEY }}
        script: |
          docker pull ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
          docker stop ai-agent || true
          docker rm ai-agent || true
          docker run -d \
            --name ai-agent \
            -p 8001:8001 \
            -e GROQ_API_KEY=${{ secrets.GROQ_API_KEY }} \
            ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
```

---

## 🧪 Testing Workflows Locally

Use [act](https://github.com/nektos/act) to test workflows locally:

```bash
# Install act
brew install act  # macOS
# or
curl https://raw.githubusercontent.com/nektos/act/master/install.sh | sudo bash

# Run workflow
act push

# Run specific job
act -j test-backend

# Run with secrets
act -s GROQ_API_KEY=your_key
```

---

## 📈 Monitoring Workflows

### View Workflow Runs

1. Go to **Actions** tab
2. Select a workflow
3. View run details, logs, and artifacts

### Download Artifacts

```bash
# Using GitHub CLI
gh run download <run-id>

# Or download from Actions tab UI
```

### View Security Alerts

1. Go to **Security** tab
2. View **Code scanning alerts**
3. Review Trivy vulnerability reports

---

## 🔍 Troubleshooting

### Workflow Fails on Push

**Check logs:**
1. Go to Actions tab
2. Click on failed workflow
3. Expand failed job
4. Review error messages

**Common issues:**
- Missing secrets
- Syntax errors in YAML
- Test failures
- Build errors

### Docker Build Fails

**Check:**
- Dockerfile syntax
- Dependencies in requirements.txt
- Frontend build process
- Available disk space

**Fix:**
```bash
# Test locally first
docker build -t test .

# Check logs
docker logs <container-id>
```

### Permission Denied

**Fix workflow permissions:**
1. Settings → Actions → General
2. Workflow permissions → Read and write
3. Save

### Rate Limiting

GitHub Actions has usage limits:
- **Free**: 2,000 minutes/month
- **Pro**: 3,000 minutes/month

**Optimize:**
- Use caching
- Run only on main branch
- Skip redundant jobs

---

## 📊 Workflow Optimization

### 1. Use Caching

Already implemented:
```yaml
- uses: actions/setup-python@v5
  with:
    cache: 'pip'

- uses: actions/setup-node@v4
  with:
    cache: 'npm'
```

### 2. Parallel Jobs

Jobs run in parallel by default unless `needs:` is specified.

### 3. Skip CI

Add to commit message:
```bash
git commit -m "docs: update README [skip ci]"
```

### 4. Conditional Execution

```yaml
if: github.ref == 'refs/heads/main'
```

---

## 🎓 Best Practices

1. **Always test locally first**
   ```bash
   pytest
   npm run build
   docker build .
   ```

2. **Use semantic versioning**
   ```bash
   git tag v1.0.0
   ```

3. **Keep secrets secure**
   - Never commit secrets
   - Use GitHub Secrets
   - Rotate keys regularly

4. **Monitor workflow usage**
   - Check Actions usage in Settings
   - Optimize long-running jobs

5. **Review security alerts**
   - Check Security tab regularly
   - Update dependencies
   - Fix vulnerabilities

---

## 📚 Additional Resources

- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Docker Build Push Action](https://github.com/docker/build-push-action)
- [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- [Trivy Security Scanner](https://github.com/aquasecurity/trivy)

---

## 🆘 Support

For issues with workflows:
1. Check workflow logs in Actions tab
2. Review this documentation
3. Test locally with `act`
4. Check GitHub Actions status page

