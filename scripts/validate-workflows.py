#!/usr/bin/env python3
"""
Workflow Path Validation Script
Validates that all GitHub Actions workflows reference correct project paths
"""

import os
import sys
import yaml
from pathlib import Path
from typing import List, Dict, Tuple

# ANSI color codes
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{BOLD}{BLUE}{'='*70}{RESET}")
    print(f"{BOLD}{BLUE}{text.center(70)}{RESET}")
    print(f"{BOLD}{BLUE}{'='*70}{RESET}\n")

def print_success(text: str):
    """Print success message"""
    print(f"{GREEN}✓{RESET} {text}")

def print_error(text: str):
    """Print error message"""
    print(f"{RED}✗{RESET} {text}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{YELLOW}⚠{RESET} {text}")

def print_info(text: str):
    """Print info message"""
    print(f"{BLUE}ℹ{RESET} {text}")

def check_file_exists(filepath: str) -> bool:
    """Check if a file exists"""
    return Path(filepath).exists()

def check_project_structure() -> Tuple[bool, List[str]]:
    """Validate project structure"""
    print_header("PROJECT STRUCTURE VALIDATION")
    
    required_files = [
        "agent.py",
        "server.py", 
        "main.py",
        "requirements.txt",
        "requirements-dev.txt",
        "Dockerfile",
        "docker-compose.yml",
        "frontend/package.json",
        "frontend/package-lock.json",
        "tools/__init__.py",
        ".github/dependabot.yml",
        ".github/workflows/ci.yml",
        ".github/workflows/ci-cd-complete.yml",
        ".github/workflows/auto-merge.yml",
        ".github/workflows/dependency-review.yml",
        ".github/workflows/security-enhanced.yml",
        ".github/workflows/docker-publish.yml",
    ]
    
    all_exist = True
    missing_files = []
    
    for filepath in required_files:
        if check_file_exists(filepath):
            print_success(f"Found: {filepath}")
        else:
            print_error(f"Missing: {filepath}")
            all_exist = False
            missing_files.append(filepath)
    
    return all_exist, missing_files

def check_workflow_paths() -> Tuple[bool, List[str]]:
    """Check for incorrect path references in workflows"""
    print_header("WORKFLOW PATH VALIDATION")
    
    workflow_dir = Path(".github/workflows")
    if not workflow_dir.exists():
        print_error("Workflow directory not found!")
        return False, ["Workflow directory missing"]
    
    issues = []
    all_valid = True
    
    # Patterns that should NOT exist
    forbidden_patterns = [
        "backend/",
        "working-directory: ./backend",
        "cache-dependency-path: backend/",
    ]
    
    for workflow_file in workflow_dir.glob("*.yml"):
        print_info(f"Checking: {workflow_file.name}")
        
        try:
            with open(workflow_file, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Check for forbidden patterns
            for pattern in forbidden_patterns:
                if pattern in content:
                    print_error(f"  Found forbidden pattern: '{pattern}'")
                    issues.append(f"{workflow_file.name}: Contains '{pattern}'")
                    all_valid = False
            
            if all_valid:
                print_success(f"  No forbidden patterns found")
                
        except Exception as e:
            print_error(f"  Error reading file: {e}")
            issues.append(f"{workflow_file.name}: Read error")
            all_valid = False
    
    return all_valid, issues

def check_dependabot_config() -> Tuple[bool, List[str]]:
    """Validate Dependabot configuration"""
    print_header("DEPENDABOT CONFIGURATION VALIDATION")
    
    dependabot_file = Path(".github/dependabot.yml")
    if not dependabot_file.exists():
        print_error("Dependabot config not found!")
        return False, ["dependabot.yml missing"]
    
    issues = []
    all_valid = True
    
    try:
        with open(dependabot_file, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        
        # Expected configurations
        expected_configs = {
            "pip": "/",
            "npm": "/frontend",
            "docker": "/",
            "github-actions": "/"
        }
        
        updates = config.get('updates', [])
        found_ecosystems = {}
        
        for update in updates:
            ecosystem = update.get('package-ecosystem')
            directory = update.get('directory')
            found_ecosystems[ecosystem] = directory
        
        # Validate each ecosystem
        for ecosystem, expected_dir in expected_configs.items():
            if ecosystem in found_ecosystems:
                actual_dir = found_ecosystems[ecosystem]
                if actual_dir == expected_dir:
                    print_success(f"{ecosystem}: directory='{actual_dir}' ✓")
                else:
                    print_error(f"{ecosystem}: Expected '{expected_dir}', got '{actual_dir}'")
                    issues.append(f"{ecosystem} has wrong directory")
                    all_valid = False
            else:
                print_warning(f"{ecosystem}: Not configured")
                issues.append(f"{ecosystem} not configured")
        
    except Exception as e:
        print_error(f"Error parsing dependabot.yml: {e}")
        issues.append("Parse error")
        all_valid = False
    
    return all_valid, issues

def check_docker_configuration() -> Tuple[bool, List[str]]:
    """Validate Dockerfile paths"""
    print_header("DOCKER CONFIGURATION VALIDATION")
    
    dockerfile = Path("Dockerfile")
    if not dockerfile.exists():
        print_error("Dockerfile not found!")
        return False, ["Dockerfile missing"]
    
    issues = []
    all_valid = True
    
    try:
        with open(dockerfile, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check for correct paths
        required_copies = [
            "COPY agent.py",
            "COPY server.py",
            "COPY main.py",
            "COPY tools/",
            "COPY frontend/package",
            "COPY --from=frontend-builder /app/frontend/dist",
        ]
        
        for copy_cmd in required_copies:
            if copy_cmd in content:
                print_success(f"Found: {copy_cmd}")
            else:
                print_warning(f"Not found: {copy_cmd}")
        
        # Check for incorrect paths
        if "COPY backend/" in content:
            print_error("Found incorrect path: 'COPY backend/'")
            issues.append("Dockerfile references backend/ directory")
            all_valid = False
        else:
            print_success("No incorrect 'backend/' references")
            
    except Exception as e:
        print_error(f"Error reading Dockerfile: {e}")
        issues.append("Dockerfile read error")
        all_valid = False
    
    return all_valid, issues

def check_package_lock() -> Tuple[bool, List[str]]:
    """Check if package-lock.json exists (required for npm ci)"""
    print_header("NPM PACKAGE LOCK VALIDATION")
    
    package_lock = Path("frontend/package-lock.json")
    
    if package_lock.exists():
        print_success("package-lock.json exists")
        
        # Check file size (should be substantial)
        size = package_lock.stat().st_size
        if size > 1000:  # At least 1KB
            print_success(f"package-lock.json size: {size:,} bytes")
            return True, []
        else:
            print_warning(f"package-lock.json is very small: {size} bytes")
            return True, ["package-lock.json may be incomplete"]
    else:
        print_error("package-lock.json not found!")
        print_info("Run 'npm install' in frontend/ directory to generate it")
        return False, ["package-lock.json missing"]

def main():
    """Main validation function"""
    print(f"\n{BOLD}GitHub Actions Workflow Validation{RESET}")
    print(f"Project: AI Agent (Python + React)")
    print(f"Date: {YELLOW}May 7, 2026{RESET}\n")
    
    all_checks_passed = True
    all_issues = []
    
    # Run all checks
    checks = [
        ("Project Structure", check_project_structure),
        ("Workflow Paths", check_workflow_paths),
        ("Dependabot Config", check_dependabot_config),
        ("Docker Config", check_docker_configuration),
        ("Package Lock", check_package_lock),
    ]
    
    results = {}
    for check_name, check_func in checks:
        passed, issues = check_func()
        results[check_name] = passed
        if not passed:
            all_checks_passed = False
            all_issues.extend(issues)
    
    # Print summary
    print_header("VALIDATION SUMMARY")
    
    for check_name, passed in results.items():
        if passed:
            print_success(f"{check_name}: PASSED")
        else:
            print_error(f"{check_name}: FAILED")
    
    print()
    
    if all_checks_passed:
        print(f"{GREEN}{BOLD}{'='*70}{RESET}")
        print(f"{GREEN}{BOLD}{'✓ ALL VALIDATIONS PASSED'.center(70)}{RESET}")
        print(f"{GREEN}{BOLD}{'='*70}{RESET}")
        print(f"\n{GREEN}Your workflows are correctly configured!{RESET}")
        print(f"{GREEN}Ready to push to GitHub.{RESET}\n")
        return 0
    else:
        print(f"{RED}{BOLD}{'='*70}{RESET}")
        print(f"{RED}{BOLD}{'✗ VALIDATION FAILED'.center(70)}{RESET}")
        print(f"{RED}{BOLD}{'='*70}{RESET}")
        print(f"\n{RED}Issues found:{RESET}")
        for issue in all_issues:
            print(f"  {RED}•{RESET} {issue}")
        print()
        return 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print(f"\n{YELLOW}Validation interrupted by user{RESET}")
        sys.exit(130)
    except Exception as e:
        print(f"\n{RED}Unexpected error: {e}{RESET}")
        sys.exit(1)
