# 🚀 Dependabot Quick Start Guide

> **TL;DR**: Automated dependency updates for your AI Agent project. Set it and (mostly) forget it.

## 📋 Prerequisites

- [x] GitHub repository
- [x] Python backend with `requirements.txt`
- [x] React frontend with `package.json`
- [x] GitHub Actions enabled

## ⚡ 5-Minute Setup

### Step 1: Enable Dependabot (Already Done! ✅)

Your repository already has:
- `.github/dependabot.yml` - Configuration file
- `.github/workflows/auto-merge.yml` - Auto-merge workflow
- `.github/workflows/dependency-review.yml` - Security checks

### Step 2: Configure Branch Protection

```bash
# Using GitHub CLI
gh repo set-default

# Enable branch protection
gh api repos/:owner/:repo/branches/main/protection \
  --method PUT \
  --field required_status_checks[strict]=true \
  --field required_status_checks[contexts][]=backend \
  --field required_status_checks[contexts][]=frontend \
  --field required_pull_request_reviews[required_approving_review_count]=1
```

Or via GitHub UI:
1. Go to **Settings** → **Branches**
2. Click **Add rule**
3. Branch name pattern: `main`
4. Check:
   - ✅ Require a pull request before merging
   - ✅ Require status checks to pass
   - ✅ Require branches to be up to date

### Step 3: Enable Security Alerts

1. Go to **Settings** → **Security & analysis**
2. Enable:
   - ✅ Dependabot alerts
   - ✅ Dependabot security updates
   - ✅ Dependabot version updates (already enabled via config)

### Step 4: Test It

```bash
# Trigger Dependabot manually (GitHub UI)
# Go to: Insights → Dependency graph → Dependabot → Check for updates

# Or wait until Monday 9 AM (scheduled time)
```

## 📊 What Happens Next?

### Monday Morning (9:00 AM ET)

```
┌─────────────────────────────────────────┐
│ Dependabot wakes up and:               │
├─────────────────────────────────────────┤
│ 1. Scans requirements.txt               │
│ 2. Scans frontend/package.json          │
│ 3. Scans Dockerfile                     │
│ 4. Scans .github/workflows/*.yml        │
│                                         │
│ 5. Finds 3 updates available:           │
│    • langchain 0.2.16 → 0.2.17 (patch) │
│    • react 18.3.1 → 18.3.2 (patch)     │
│    • vite 5.4.2 → 5.4.3 (patch)        │
│                                         │
│ 6. Creates 3 pull requests              │
└─────────────────────────────────────────┘
```

### Automatic Actions

```
PR #123: Bump langchain from 0.2.16 to 0.2.17
├─ CI runs: ✅ Tests pass
├─ Security scan: ✅ No vulnerabilities
├─ Auto-merge: ✅ Merged (patch update)
└─ Status: MERGED

PR #124: Bump react from 18.3.1 to 18.3.2
├─ CI runs: ✅ Tests pass
├─ Security scan: ✅ No vulnerabilities
├─ Auto-merge: ✅ Merged (patch update)
└─ Status: MERGED

PR #125: Bump vite from 5.4.2 to 5.4.3
├─ CI runs: ✅ Tests pass
├─ Security scan: ✅ No vulnerabilities
├─ Auto-merge: ✅ Merged (patch update)
└─ Status: MERGED
```

## 🎯 What Gets Auto-Merged?

### ✅ Always Auto-Merged

| Update Type | Example | Why Safe? |
|-------------|---------|-----------|
| **Patch updates** | `0.2.16` → `0.2.17` | Bug fixes only, no API changes |
| **GitHub Actions** | `actions/checkout@v3` → `actions/checkout@v4` | Isolated from app code |
| **Dev tools (minor)** | `pytest 8.0.0` → `pytest 8.1.0` | No runtime impact |

### ⚠️ Manual Review Required

| Update Type | Example | Why Risky? |
|-------------|---------|------------|
| **Major updates** | `langchain 0.x` → `langchain 1.x` | Breaking API changes |
| **AI SDKs (minor)** | `openai 1.0.0` → `openai 1.1.0` | Model params change |
| **Framework updates** | `react 18` → `react 19` | Migration required |

## 🔍 How to Review a PR

### Quick Review (2 minutes)

```bash
# 1. Check the PR
gh pr view 123

# 2. Read the changelog
# Click the "Release notes" link in the PR description

# 3. Check if tests pass
# Look for green checkmarks in the PR

# 4. Merge if safe
gh pr merge 123 --squash
```

### Thorough Review (10 minutes)

```bash
# 1. Checkout the PR
gh pr checkout 123

# 2. Install dependencies
pip install -r requirements.txt
cd frontend && npm install

# 3. Run tests locally
pytest tests/ -v
npm run test

# 4. Test the app
python agent.py
npm run dev

# 5. Merge if everything works
gh pr merge 123 --squash
```

## 🚨 Security Alerts

### Critical Vulnerability Detected

```
🚨 CRITICAL: CVE-2024-12345 in fastapi

Severity: 9.8 (CRITICAL)
Package: fastapi 0.110.0
Fixed in: 0.110.3

Dependabot will create a PR within 1 hour.
```

**What to do:**

1. **Wait for Dependabot PR** (usually < 1 hour)
2. **Review the CVE** (click the link in the alert)
3. **Test the fix** (checkout PR, run tests)
4. **Merge immediately** (don't wait for scheduled reviews)
5. **Deploy to production** (ASAP)

## 📈 Monitoring

### Check Dependabot Status

```bash
# View all Dependabot PRs
gh pr list --author "dependabot[bot]"

# View Dependabot logs
# Go to: Insights → Dependency graph → Dependabot
```

### Weekly Checklist

```markdown
## Monday Morning Checklist

- [ ] Check for new Dependabot PRs
- [ ] Review any PRs that weren't auto-merged
- [ ] Check for security alerts
- [ ] Merge approved PRs
- [ ] Deploy to staging (if needed)
```

## 🛠️ Customization

### Change Update Schedule

```yaml
# .github/dependabot.yml

schedule:
  interval: "daily"    # Instead of weekly
  # or
  interval: "monthly"  # For stable projects
```

### Add More Ignore Rules

```yaml
# .github/dependabot.yml

ignore:
  # Ignore a specific package
  - dependency-name: "problematic-package"
  
  # Ignore a specific version
  - dependency-name: "package-name"
    versions: ["1.2.3"]
```

### Adjust Auto-Merge Rules

```yaml
# .github/workflows/auto-merge.yml

# Add more packages to auto-merge
if: |
  steps.meta.outputs.update-type == 'version-update:semver-minor' && (
    contains(steps.meta.outputs.dependency-names, 'your-safe-package')
  )
```

## 🐛 Troubleshooting

### Problem: No PRs Created

**Check:**
```bash
# 1. Verify dependabot.yml syntax
cat .github/dependabot.yml | yamllint -

# 2. Check Dependabot logs
# Go to: Insights → Dependency graph → Dependabot

# 3. Check for existing PRs (may have hit limit)
gh pr list --author "dependabot[bot]"
```

### Problem: Auto-Merge Not Working

**Check:**
```bash
# 1. Verify workflow permissions
# .github/workflows/auto-merge.yml needs:
# permissions:
#   contents: write
#   pull-requests: write

# 2. Check if CI passed
gh pr checks 123

# 3. Check branch protection rules
# Settings → Branches → main
```

### Problem: Too Many PRs

**Solution:**
```yaml
# .github/dependabot.yml

# Reduce PR limit
open-pull-requests-limit: 5  # Instead of 10

# Group more dependencies
groups:
  all-patches:
    patterns: ["*"]
    update-types: ["patch"]
```

## 📚 Learn More

- **Full Guide**: See `DEPENDABOT_MASTERCLASS.md` for comprehensive documentation
- **Security Policy**: See `SECURITY.md` for vulnerability reporting
- **GitHub Docs**: https://docs.github.com/en/code-security/dependabot

## 🎓 Best Practices

### ✅ DO

1. Review changelogs before merging
2. Test major updates locally
3. Keep dependencies pinned
4. Enable security alerts
5. Merge security patches immediately

### ❌ DON'T

1. Auto-merge major updates
2. Ignore security alerts
3. Skip testing
4. Use unpinned versions
5. Disable Dependabot

## 🤝 Team Workflow

### For Developers

1. **Monday morning**: Check for Dependabot PRs
2. **Review**: Read changelogs, check tests
3. **Test**: Checkout PR, test locally (if needed)
4. **Merge**: Approve and merge
5. **Monitor**: Watch for issues in staging

### For Security Team

1. **Daily**: Monitor security alerts
2. **Immediate**: Review critical CVEs
3. **Weekly**: Audit dependency updates
4. **Monthly**: Review Dependabot configuration

### For DevOps Team

1. **Weekly**: Check CI/CD workflows
2. **Monthly**: Review auto-merge rules
3. **Quarterly**: Audit branch protection rules

## 📞 Support

**Questions?** Ask in:
- Slack: `#engineering-support`
- Email: `devops@your-company.com`
- GitHub Discussions: https://github.com/YOUR_ORG/YOUR_REPO/discussions

---

**Last Updated**: 2026-05-07  
**Maintained by**: DevSecOps Team
