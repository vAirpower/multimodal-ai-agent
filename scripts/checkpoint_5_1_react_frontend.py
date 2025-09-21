#!/usr/bin/env python3
"""
Phase 5.1 Verification Script: React Frontend Setup
Verifies that the React TypeScript frontend is properly configured
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, List, Tuple

# Colors for output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(message: str):
    print(f"\n{BOLD}{BLUE}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE}{message}{RESET}")
    print(f"{BOLD}{BLUE}{'='*60}{RESET}")

def print_success(message: str):
    print(f"{GREEN}✓{RESET} {message}")

def print_warning(message: str):
    print(f"{YELLOW}⚠{RESET} {message}")

def print_error(message: str):
    print(f"{RED}✗{RESET} {message}")

def check_frontend_structure() -> Tuple[bool, List[str]]:
    """Check if frontend directory structure exists"""
    errors = []
    frontend_dir = Path("frontend")
    
    required_dirs = [
        "src",
        "src/components",
        "src/contexts", 
        "src/hooks",
        "src/services",
        "src/utils",
        "public"
    ]
    
    for dir_path in required_dirs:
        full_path = frontend_dir / dir_path
        if not full_path.exists():
            errors.append(f"Missing directory: {full_path}")
        else:
            print_success(f"Directory exists: {full_path}")
    
    return len(errors) == 0, errors

def check_configuration_files() -> Tuple[bool, List[str]]:
    """Check if all configuration files exist"""
    errors = []
    config_files = {
        "frontend/package.json": {
            "required_keys": ["name", "scripts", "dependencies", "devDependencies"],
            "required_deps": ["react", "react-dom", "react-router-dom", "axios", "zustand"]
        },
        "frontend/tsconfig.json": {
            "required_keys": ["compilerOptions", "include"],
            "check_json": True
        },
        "frontend/tsconfig.node.json": {
            "required_keys": ["compilerOptions", "include"],
            "check_json": True
        },
        "frontend/vite.config.ts": {
            "check_exists": True
        },
        "frontend/tailwind.config.js": {
            "check_exists": True
        },
        "frontend/postcss.config.js": {
            "check_exists": True
        },
        "frontend/index.html": {
            "check_exists": True
        }
    }
    
    for file_path, checks in config_files.items():
        path = Path(file_path)
        if not path.exists():
            errors.append(f"Missing configuration file: {file_path}")
            continue
        
        print_success(f"Configuration file exists: {file_path}")
        
        if checks.get("check_json") or "required_keys" in checks:
            try:
                with open(path, 'r') as f:
                    data = json.loads(f.read()) if file_path.endswith('.json') else {}
                    
                if "required_keys" in checks:
                    for key in checks["required_keys"]:
                        if key not in data:
                            errors.append(f"Missing key '{key}' in {file_path}")
                
                if "required_deps" in checks:
                    deps = data.get("dependencies", {})
                    for dep in checks["required_deps"]:
                        if dep not in deps:
                            errors.append(f"Missing dependency '{dep}' in {file_path}")
                        
            except json.JSONDecodeError as e:
                errors.append(f"Invalid JSON in {file_path}: {e}")
            except Exception as e:
                errors.append(f"Error reading {file_path}: {e}")
    
    return len(errors) == 0, errors

def check_source_files() -> Tuple[bool, List[str]]:
    """Check if source files exist"""
    errors = []
    source_files = [
        "frontend/src/main.tsx",
        "frontend/src/App.tsx",
        "frontend/src/index.css",
        "frontend/src/types/index.ts"
    ]
    
    for file_path in source_files:
        path = Path(file_path)
        if not path.exists():
            errors.append(f"Missing source file: {file_path}")
        else:
            print_success(f"Source file exists: {file_path}")
            
    return len(errors) == 0, errors

def check_package_json_scripts() -> Tuple[bool, List[str]]:
    """Check if package.json has required scripts"""
    errors = []
    package_path = Path("frontend/package.json")
    
    if package_path.exists():
        try:
            with open(package_path, 'r') as f:
                data = json.loads(f.read())
                scripts = data.get("scripts", {})
                
                required_scripts = ["dev", "build", "preview", "lint"]
                for script in required_scripts:
                    if script not in scripts:
                        errors.append(f"Missing script '{script}' in package.json")
                    else:
                        print_success(f"Script '{script}' found: {scripts[script]}")
                        
        except Exception as e:
            errors.append(f"Error reading package.json: {e}")
    else:
        errors.append("package.json not found")
        
    return len(errors) == 0, errors

def check_typescript_config() -> Tuple[bool, List[str]]:
    """Check TypeScript configuration"""
    errors = []
    tsconfig_path = Path("frontend/tsconfig.json")
    
    if tsconfig_path.exists():
        try:
            with open(tsconfig_path, 'r') as f:
                data = json.loads(f.read())
                compiler_options = data.get("compilerOptions", {})
                
                required_options = ["strict", "jsx", "module", "target"]
                for option in required_options:
                    if option not in compiler_options:
                        errors.append(f"Missing TypeScript option '{option}'")
                    else:
                        print_success(f"TypeScript option '{option}': {compiler_options[option]}")
                        
        except Exception as e:
            errors.append(f"Error reading tsconfig.json: {e}")
    else:
        errors.append("tsconfig.json not found")
        
    return len(errors) == 0, errors

def check_vite_config() -> Tuple[bool, List[str]]:
    """Check Vite configuration"""
    errors = []
    vite_config_path = Path("frontend/vite.config.ts")
    
    if vite_config_path.exists():
        with open(vite_config_path, 'r') as f:
            content = f.read()
            
            # Check for essential configurations
            checks = [
                ("React plugin", "@vitejs/plugin-react"),
                ("Path aliases", "alias:"),
                ("Server proxy", "proxy:"),
                ("Port configuration", "port:")
            ]
            
            for check_name, check_str in checks:
                if check_str in content:
                    print_success(f"{check_name} configured in vite.config.ts")
                else:
                    errors.append(f"Missing {check_name} in vite.config.ts")
    else:
        errors.append("vite.config.ts not found")
        
    return len(errors) == 0, errors

def main():
    print_header("Phase 5.1: React Frontend Setup Verification")
    
    # Change to project directory
    project_dir = Path(__file__).parent.parent
    os.chdir(project_dir)
    
    all_passed = True
    results = {}
    
    # Run all checks
    checks = [
        ("Frontend Structure", check_frontend_structure),
        ("Configuration Files", check_configuration_files),
        ("Source Files", check_source_files),
        ("Package Scripts", check_package_json_scripts),
        ("TypeScript Config", check_typescript_config),
        ("Vite Config", check_vite_config)
    ]
    
    for check_name, check_func in checks:
        print(f"\n{BOLD}Checking {check_name}...{RESET}")
        passed, errors = check_func()
        results[check_name] = passed
        
        if not passed:
            all_passed = False
            for error in errors:
                print_error(error)
    
    # Print summary
    print_header("Verification Summary")
    
    for check_name, passed in results.items():
        status = f"{GREEN}PASSED{RESET}" if passed else f"{RED}FAILED{RESET}"
        print(f"{check_name}: {status}")
    
    if all_passed:
        print(f"\n{GREEN}{BOLD}✓ Phase 5.1 React Frontend Setup Complete!{RESET}")
        print(f"{GREEN}All frontend configuration files are properly set up.{RESET}")
        print(f"\n{BLUE}Next Steps:{RESET}")
        print("1. Run 'npm install' in the frontend directory")
        print("2. Start the development server with 'npm run dev'")
        print("3. Begin implementing React components")
    else:
        print(f"\n{RED}{BOLD}✗ Phase 5.1 verification failed!{RESET}")
        print("Please fix the errors above before continuing.")
        sys.exit(1)
    
    # Save results
    results_file = Path("checkpoint_5_1_results.json")
    with open(results_file, 'w') as f:
        json.dump({
            "phase": "5.1",
            "name": "React Frontend Setup",
            "passed": all_passed,
            "checks": results
        }, f, indent=2)
    
    print(f"\nResults saved to: {results_file}")

if __name__ == "__main__":
    main()
