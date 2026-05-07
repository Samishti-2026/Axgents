# ✅ Dependabot Deployment Checklist

Use this checklist to deploy Dependabot to your GitHub repository.

---

## Pre-Deployment Tests

### ✅ Local Validation (Completed)

- [x] Run validation script: `python validate-dependabot.py`
- [x] Run test suite: `python test-dependabot.py`
- [x] Verify YAML syntax for all workflows
- [x] Check dependency files exist
- [x] Verify documentation is complete
- [x] All files committed to git

**Status**: ✅ All tests passed (7/7)

---

## Deployment Steps

### Step 1: Push to GitHub

```bash
# Push all changes to main branch
git push origin main
```

**Expected Result**: All files uploaded to GitHub

**Verification**:
- [ ] Go to your GitHub repository
- [ ] Verify `.github/dependabot.yml` exists
- [ ] Verify `.github/workflows/` contains 4 workflow files
- [ ] Verify `SECURITY.md` is visible

---

### Step 2: Enable Dependabot Alerts

1. Go to your repository on GitHub
2. Click **Settings** → **Security & analysis**
3. Enable the following:

- [ ] **Dependabot alerts** - Click "Enable"
- [ ] **Dependabot security updates** - Click "Enable"
- [ ] **Dependabot version updates** - Already enabled via config

**Expected Result**: All three Dependabot features enabled

**Verification**:
- [ ] All three show "Enabled" status
- [ ] No error messages

---

### Step 3: Configure Branch Protection

1. Go to **Settings** → **Branches**
2. Click **Add rule** (or edit existing rule for `main`)
3. Configure the following:

#### Branch name pattern
```
main
```

#### Protection Rules

**Require a pull request before merging**
- [ ] Enable this option
- [ ] Require approvals: `1`
- [ ] Dismiss stale pull request approvals when new commits are pushed
- [ ] Require review from Code Owners (optional)

**Require status checks to pass before merging**
- [ ] Enable this option
- [ ] Require branches to be up to date before merging
- [ ] Add required status checks:
  - [ ] `backend` (from ci.yml)
  - [ ] `frontend` (from ci.yml)
  - [ ] `codeql` (from ci.yml)
  - [ ] `dependency-review` (from dependency-review.yml)

**Additional Settings**
- [ ] Require conversation resolution before merging
- [ ] Require signed commits (optional but recommended)
- [ ] Require linear history
- [ ] Include administrators

**Do NOT enable**
- [ ] ❌ Allow force pushes
- [ ] ❌ Allow deletions

4. Click **Create** or **Save changes**

**Expected Result**: Branch protection rules active

**Verification**:
- [ ] Try to push directly to main (should be blocked)
- [ ] Branch protection badge shows on main branch

---

### Step 4: Configure GitHub Secrets (If Using Private Registries)

Only needed if you use private npm or PyPI registries.

1. Go to **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Add secrets:

For private PyPI:
- [ ] `PYPI_USERNAME` - Your PyPI username
- [ ] `PYPI_PASSWORD` - Your PyPI password/token

For private npm:
- [ ] `NPM_TOKEN` - Your npm access token

For Snyk (optional):
- [ ] `SNYK_TOKEN` - Your Snyk API token

**Expected Result**: Secrets stored securely

**Verification**:
- [ ] Secrets show in the list (values hidden)

---

### Step 5: Test Dependabot Manually

1. Go to **Insights** → **Dependency graph**
2. Click **Dependabot** tab
3. Click **Check for updates** button

**Expected Result**: Dependabot runs immediately

**What to Watch For**:
- [ ] "Last checked: just now" appears
- [ ] If updates available: PRs created within 5 minutes
- [ ] If no updates: "All dependencies are up to date"

**Verification**:
- [ ] Check **Pull requests** tab for new Dependabot PRs
- [ ] PRs have correct labels (dependencies, python, npm, etc.)
- [ ] CI workflows triggered automatically

---

### Step 6: Review First Dependabot PR

When Dependabot creates its first PR:

1. **Review the PR**
   - [ ] Read the changelog
   - [ ] Check the update type (patch/minor/major)
   - [ ] Verify CI status (all checks should pass)

2. **Check Auto-Merge Behavior**
   - [ ] If patch update: Should auto-merge within 5 minutes
   - [ ] If minor update (AI SDK): Should wait for manual review
   - [ ] If major update: Should be labeled "needs-review"

3. **Test Locally (Optional)**
   ```bash
   # Checkout the PR
   gh pr checkout <PR_NUMBER>
   
   # Install dependencies
   pip install -r requirements.txt
   cd frontend && npm install
   
   # Run tests
   pytest tests/
   npm run test
   ```

4. **Merge or Close**
   - [ ] If tests pass: Approve and merge
   - [ ] If tests fail: Investigate and fix
   - [ ] If not needed: Close with comment

---

### Step 7: Monitor First Week

**Daily Checks** (First Week):
- [ ] Monday: Check for new Dependabot PRs
- [ ] Tuesday: Verify auto-merged PRs didn't break anything
- [ ] Wednesday: Review any pending PRs
- [ ] Thursday: Check security alerts
- [ ] Friday: Review week's activity

**What to Monitor**:
- [ ] Number of PRs created
- [ ] Auto-merge success rate
- [ ] CI failure rate
- [ ] Security alerts
- [ ] Team feedback

---

### Step 8: Adjust Configuration (If Needed)

Based on first week's experience, adjust `.github/dependabot.yml`:

**Too Many PRs?**
```yaml
# Reduce PR limit
open-pull-requests-limit: 5  # Instead of 10

# Or change schedule
schedule:
  interval: "monthly"  # Instead of weekly
```

**Too Few Auto-Merges?**
```yaml
# Add more packages to auto-merge in auto-merge.yml
if: |
  contains(steps.meta.outputs.dependency-names, 'your-safe-package')
```

**Specific Package Issues?**
```yaml
# Add ignore rule
ignore:
  - dependency-name: "problematic-package"
    versions: ["1.2.3"]
```

---

## Post-Deployment Verification

### ✅ Checklist

- [ ] Dependabot is enabled in GitHub settings
- [ ] Branch protection rules are active
- [ ] First manual scan completed successfully
- [ ] At least one PR created and reviewed
- [ ] Auto-merge workflow tested
- [ ] CI workflows running correctly
- [ ] Security scans passing
- [ ] Team notified and trained
- [ ] Documentation accessible to team
- [ ] Monitoring dashboard set up (optional)

---

## Success Criteria

### Week 1
- [ ] Dependabot creates PRs on Monday
- [ ] At least 50% of PRs auto-merge
- [ ] No production incidents from auto-merged updates
- [ ] Team comfortable reviewing PRs

### Month 1
- [ ] 70%+ auto-merge rate
- [ ] Security patches merged within 24 hours
- [ ] All dependencies < 30 days old
- [ ] Team fully autonomous with Dependabot

---

## Rollback Plan

If something goes wrong:

### Disable Dependabot
1. Go to **Settings** → **Security & analysis**
2. Click **Disable** for Dependabot version updates
3. Close all open Dependabot PRs

### Disable Auto-Merge
1. Edit `.github/workflows/auto-merge.yml`
2. Change `if: github.actor == 'dependabot[bot]'` to `if: false`
3. Commit and push

### Revert Changes
```bash
# Find the commit before Dependabot implementation
git log --oneline

# Revert to that commit
git revert <commit-hash>

# Push
git push origin main
```

---

## Support

### Questions?
- **Documentation**: See `DEPENDABOT_README.md`
- **Quick Start**: See `DEPENDABOT_QUICKSTART.md`
- **Troubleshooting**: See `DEPENDABOT_MASTERCLASS.md` section 11

### Issues?
- **Dependabot not working**: Check GitHub Insights → Dependency graph → Dependabot
- **CI failing**: Check Actions tab for error logs
- **Auto-merge not working**: Verify workflow permissions

### Team Training
- **Developers**: Read `DEPENDABOT_QUICKSTART.md` (5 minutes)
- **Security Team**: Read `SECURITY.md` (10 minutes)
- **DevOps Team**: Read `DEPENDABOT_MASTERCLASS.md` (60 minutes)

---

## Timeline

### Immediate (Today)
- [ ] Push to GitHub
- [ ] Enable Dependabot
- [ ] Configure branch protection
- [ ] Test manually

### This Week
- [ ] Monitor first PRs
- [ ] Train team
- [ ] Adjust configuration

### This Month
- [ ] Review metrics
- [ ] Optimize auto-merge rules
- [ ] Document lessons learned

---

## Metrics to Track

| Metric | Target | How to Measure |
|--------|--------|----------------|
| Auto-merge rate | > 70% | Count auto-merged / total PRs |
| Security patch time | < 24 hours | Time from alert to production |
| Dependency freshness | < 30 days | Check dependency ages |
| Failed PR rate | < 10% | Count failed CI / total PRs |
| Manual review time | < 2 days | Time from PR to merge |

---

## Sign-Off

### Deployment Team

- [ ] **Developer Lead**: Reviewed and approved
- [ ] **Security Lead**: Reviewed and approved
- [ ] **DevOps Lead**: Reviewed and approved

### Deployment Date

**Date**: _______________

**Deployed by**: _______________

**Status**: _______________

---

## Next Review

**Scheduled Review Date**: _______________ (1 week after deployment)

**Review Agenda**:
- Dependabot activity summary
- Auto-merge success rate
- Security alerts handled
- Team feedback
- Configuration adjustments needed

---

**Ready to deploy? Start with Step 1!** 🚀
