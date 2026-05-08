# 🚀 Quick Reference - GitHub Actions & Dependabot

## ⚡ One-Command Deploy

```bash
# Add, commit, and push everything
git add .github/ *.md validate-workflows.py && \
git commit -m "ci: add GitHub Actions workflows and Dependabot" && \
git push origin main
```

---

## 📁 Project Structure (Confirmed ✅)

```
Root/
├── agent.py, server.py, main.py    # Python at ROOT
├── requirements.txt                # At ROOT
├── frontend/                       # Frontend in SUBFOLDER
│   ├── package.json
│   └── package-lock.json
└── .github/
    ├── dependabot.yml
    └── workflows/
```

---

## 🔄 Workflow Files (7 Total)

| File | Purpose | Trigger |
|------|---------|---------|
| `ci.yml` | Basic CI | PR, Push |
| `ci-cd-complete.yml` | Full pipeline | PR, Push, Manual |
| `auto-merge.yml` | Auto-merge deps | Dependabot PR |
| `dependency-review.yml` | Security review | PR |
| `security-enhanced.yml` | 8-layer security | PR, Push, Weekly |
| `docker-publish.yml` | Publish images | Release, Manual |
| `dependabot.yml` | Dependency updates | Weekly (Mon) |

---

## 🤖 Dependabot Schedule

| Time | Ecosystem | What Updates |
|------|-----------|--------------|
| Mon 09:00 ET | Python pip | LangChain, FastAPI, etc. |
| Mon 09:30 ET | npm | React, Vite, etc. |
| Mon 10:00 ET | Docker | Base images |
| Mon 10:30 ET | GitHub Actions | Action versions |

---

## ✅ Auto-Merge Rules

**Will Auto-Merge** (after CI passes):
- ✅ All patch updates (`1.2.3` → `1.2.4`)
- ✅ Dev tools minor (`eslint`, `prettier`, `ruff`, `pytest`, `black`, `mypy`)
- ✅ GitHub Actions updates

**Requires Manual Review**:
- ⚠️ Minor updates (runtime dependencies)
- ⚠️ Major updates (any)
- ⚠️ AI SDKs (`langchain`, `openai`, etc.)

---

## 🛡️ Security Scans (8 Layers)

1. **Trivy** - Vulnerability scanning
2. **CodeQL** - Code analysis (Python + JS)
3. **pip-audit** - Python vulnerabilities
4. **Safety** - Python security
5. **npm audit** - JavaScript vulnerabilities
6. **OSSF Scorecard** - Supply chain security
7. **Gitleaks** - Secret detection
8. **license-checker** - License compliance

---

## 🔍 Validation Commands

```bash
# Full validation
python validate-workflows.py

# Check for wrong paths
grep -r "backend/" .github/workflows/

# Validate YAML
python -c "import yaml; yaml.safe_load(open('.github/dependabot.yml'))"

# Check structure
ls agent.py server.py main.py frontend/package.json
```

---

## 📊 Expected Behavior

### On Pull Request
```
PR → ci.yml + ci-cd-complete.yml + security-enhanced.yml
     ↓
     Backend checks (Python)
     Frontend checks (React)
     Security scans (8 layers)
     CodeQL analysis
```

### On Dependabot PR
```
Dependabot PR → All above + dependency-review.yml + auto-merge.yml
                ↓
                Security review
                Auto-merge if safe
                Manual review if major
```

### On Push to Main
```
Push → ci.yml + ci-cd-complete.yml + security-enhanced.yml
       ↓
       All checks + Docker build
```

---

## 🎯 Path Configuration (Validated ✅)

### Python (Root)
```yaml
run: |
  pip install -r requirements.txt
  mypy agent.py server.py main.py
  python -m py_compile tools/*.py
```

### Frontend (Subfolder)
```yaml
defaults:
  run:
    working-directory: ./frontend

- uses: actions/setup-node@v4
  with:
    cache-dependency-path: frontend/package-lock.json
```

### Docker (Root Context)
```yaml
- uses: docker/build-push-action@v5
  with:
    context: .  # Root
```

### Dependabot
```yaml
- package-ecosystem: "pip"
  directory: "/"           # Root

- package-ecosystem: "npm"
  directory: "/frontend"   # Subfolder
```

---

## 🚦 Status Indicators

| Check | Status |
|-------|--------|
| Project Structure | ✅ PASSED |
| Workflow Paths | ✅ PASSED |
| Dependabot Config | ✅ PASSED |
| Docker Config | ✅ PASSED |
| Package Lock | ✅ PASSED |

---

## 📚 Documentation Files

| File | Size | Purpose |
|------|------|---------|
| `DEPENDABOT_MASTERCLASS.md` | 74 KB | Complete guide |
| `DEPENDABOT_QUICKSTART.md` | 9 KB | 5-min start |
| `DOCKER_BUILD_GUIDE.md` | 17 KB | Docker guide |
| `WORKFLOW_VALIDATION.md` | 11 KB | Validation report |
| `WORKFLOWS_READY.md` | 7 KB | Deploy guide |
| `QUICK_REFERENCE.md` | 3 KB | This file |

---

## 🔧 Common Commands

### Local Testing
```bash
# Install act (GitHub Actions local runner)
choco install act-cli

# Test CI workflow
act pull_request -W .github/workflows/ci.yml
```

### Docker Build
```bash
# Build image
docker build -t ai-agent .

# Run container
docker run -p 8001:8001 ai-agent

# Or use docker-compose
docker-compose up
```

### Frontend Development
```bash
cd frontend
npm install
npm run dev
```

### Python Development
```bash
pip install -r requirements.txt
pip install -r requirements-dev.txt
python server.py
```

---

## 🆘 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Workflows not running | Check Actions tab enabled |
| Dependabot not creating PRs | Wait until Monday 09:00 ET |
| CI failures | Check logs in Actions tab |
| Docker build fails | Verify package-lock.json exists |
| Path errors | Run `python validate-workflows.py` |

---

## 🎉 Success Checklist

- [x] All files in correct locations
- [x] No `backend/` references
- [x] Validation script passes
- [x] Documentation complete
- [x] Ready to push

**Status**: ✅ **READY TO DEPLOY**

---

## 🚀 Deploy Now

```bash
git add .github/ *.md validate-workflows.py
git commit -m "ci: add GitHub Actions workflows and Dependabot"
git push origin main
```

Then:
1. Go to GitHub → Actions tab
2. Watch workflows run
3. Check Security → Dependabot
4. Wait for Monday for first PRs

---

**Generated**: May 7, 2026  
**Validation**: ✅ ALL CHECKS PASSED  
**Status**: 🚀 READY TO DEPLOY
