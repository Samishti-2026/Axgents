#!/usr/bin/env python3
"""
Dependabot Configuration Validator

This script validates your Dependabot setup to ensure everything is configured correctly.
"""

import os
import sys
import yaml
from pathlib import Path

def print_status(message, status="info"):
    """Print colored status messages"""
    colors = {
        "success": "\033[92m✓\033[0m",
        "error": "\033[91m✗\033[0m",
        "warning": "\033[93m⚠\033[0m",
        "info": "\033[94mℹ\033[0m"
    }
    print(f"{colors.get(status, '')} {message}")

def check_file_exists(filepath, description):
    """Check if a file exists"""
    if os.path.exists(filepath):
        print_status(f"{description} exists: {filepath}", "success")
        return True
    else:
        print_status(f"{description} missing: {filepath}", "error")
        return False

def validate_dependabot_yml():
    """Validate dependabot.yml configuration"""
    print("\n" + "="*60)
    print("VALIDATING DEPENDABOT CONFIGURATION")
    print("="*60 + "\n")
    
    filepath = ".github/dependabot.yml"
    
    if not check_file_exists(filepath, "Dependabot config"):
        return False
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # Check version
        if config.get('version') == 2:
            print_status("Config version is 2 (correct)", "success")
        else:
            print_status("Config version should be 2", "error")
            return False
        
        # Check updates
        updates = config.get('updates', [])
        if not updates:
            print_status("No updates configured", "error")
            return False
        
        print_status(f"Found {len(updates)} package ecosystems", "success")
        
        ecosystems = []
        for update in updates:
            ecosystem = update.get('package-ecosystem')
            directory = update.get('directory')
            schedule = update.get('schedule', {})
            
            ecosystems.append(ecosystem)
            print(f"\n  📦 {ecosystem}")
            print(f"     Directory: {directory}")
            print(f"     Schedule: {schedule.get('interval', 'not set')}")
            
            # Check for groups
            groups = update.get('groups', {})
            if groups:
                print(f"     Groups: {len(groups)} configured")
            
            # Check for ignore rules
            ignore = update.get('ignore', [])
            if ignore:
                print(f"     Ignore rules: {len(ignore)} configured")
        
        # Check for required ecosystems
        required = ['pip', 'npm', 'docker', 'github-actions']
        missing = [e for e in required if e not in ecosystems]
        
        if missing:
            print_status(f"\nMissing ecosystems: {', '.join(missing)}", "warning")
        else:
            print_status("\nAll required ecosystems configured", "success")
        
        return True
        
    except yaml.YAMLError as e:
        print_status(f"YAML syntax error: {e}", "error")
        return False
    except Exception as e:
        print_status(f"Error reading config: {e}", "error")
        return False

def validate_workflows():
    """Validate GitHub Actions workflows"""
    print("\n" + "="*60)
    print("VALIDATING GITHUB ACTIONS WORKFLOWS")
    print("="*60 + "\n")
    
    workflows = {
        ".github/workflows/ci.yml": "CI workflow",
        ".github/workflows/auto-merge.yml": "Auto-merge workflow",
        ".github/workflows/dependency-review.yml": "Dependency review workflow",
        ".github/workflows/security-enhanced.yml": "Security scanning workflow"
    }
    
    all_exist = True
    for filepath, description in workflows.items():
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def validate_dependencies():
    """Validate dependency files"""
    print("\n" + "="*60)
    print("VALIDATING DEPENDENCY FILES")
    print("="*60 + "\n")
    
    files = {
        "requirements.txt": "Python production dependencies",
        "requirements-dev.txt": "Python development dependencies",
        "frontend/package.json": "JavaScript dependencies",
        "frontend/package-lock.json": "JavaScript lock file"
    }
    
    all_exist = True
    for filepath, description in files.items():
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def validate_security():
    """Validate security files"""
    print("\n" + "="*60)
    print("VALIDATING SECURITY CONFIGURATION")
    print("="*60 + "\n")
    
    files = {
        "SECURITY.md": "Security policy",
        ".github/CODEOWNERS": "Code owners",
        "audit-ci.json": "npm audit configuration"
    }
    
    all_exist = True
    for filepath, description in files.items():
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def validate_documentation():
    """Validate documentation files"""
    print("\n" + "="*60)
    print("VALIDATING DOCUMENTATION")
    print("="*60 + "\n")
    
    files = {
        "DEPENDABOT_README.md": "Documentation hub",
        "DEPENDABOT_QUICKSTART.md": "Quick start guide",
        "DEPENDABOT_MASTERCLASS.md": "Comprehensive guide",
        "DEPENDABOT_ARCHITECTURE.md": "Architecture diagrams"
    }
    
    all_exist = True
    for filepath, description in files.items():
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def check_git_status():
    """Check if files are committed"""
    print("\n" + "="*60)
    print("CHECKING GIT STATUS")
    print("="*60 + "\n")
    
    try:
        import subprocess
        result = subprocess.run(['git', 'status', '--short'], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            if result.stdout.strip():
                print_status("Uncommitted changes found:", "warning")
                print(result.stdout)
            else:
                print_status("All files committed", "success")
            return True
        else:
            print_status("Not a git repository", "warning")
            return False
    except Exception as e:
        print_status(f"Could not check git status: {e}", "warning")
        return False

def print_next_steps():
    """Print next steps"""
    print("\n" + "="*60)
    print("NEXT STEPS")
    print("="*60 + "\n")
    
    steps = [
        "1. Push changes to GitHub:",
        "   git push origin main",
        "",
        "2. Enable Dependabot in GitHub:",
        "   Settings → Security & analysis → Enable Dependabot alerts",
        "",
        "3. Configure branch protection:",
        "   Settings → Branches → Add rule for 'main'",
        "   ✓ Require pull request reviews",
        "   ✓ Require status checks to pass",
        "",
        "4. Test Dependabot:",
        "   Insights → Dependency graph → Dependabot → Check for updates",
        "",
        "5. Monitor for PRs:",
        "   Dependabot will create PRs on Monday mornings",
        "",
        "6. Read the documentation:",
        "   Start with DEPENDABOT_QUICKSTART.md"
    ]
    
    for step in steps:
        print(step)

def main():
    """Main validation function"""
    print("\n" + "="*60)
    print("DEPENDABOT CONFIGURATION VALIDATOR")
    print("="*60)
    
    results = {
        "Dependabot Config": validate_dependabot_yml(),
        "GitHub Workflows": validate_workflows(),
        "Dependency Files": validate_dependencies(),
        "Security Files": validate_security(),
        "Documentation": validate_documentation(),
        "Git Status": check_git_status()
    }
    
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60 + "\n")
    
    for check, passed in results.items():
        status = "success" if passed else "error"
        print_status(f"{check}: {'PASSED' if passed else 'FAILED'}", status)
    
    all_passed = all(results.values())
    
    if all_passed:
        print_status("\n✨ All validations passed! Dependabot is ready to use.", "success")
        print_next_steps()
        return 0
    else:
        print_status("\n⚠️  Some validations failed. Please fix the issues above.", "error")
        return 1

if __name__ == "__main__":
    sys.exit(main())
