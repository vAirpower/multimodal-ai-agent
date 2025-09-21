#!/usr/bin/env python3
"""
Phase 5.4: Component Integration Validation Script
Validates that UI components are properly integrated across all pages
"""

import os
import sys
import re
from pathlib import Path
from typing import Dict, List, Tuple
from datetime import datetime

# Color codes for output
GREEN = '\033[92m'
YELLOW = '\033[93m'
RED = '\033[91m'
BLUE = '\033[94m'
RESET = '\033[0m'
BOLD = '\033[1m'

def print_header(title: str):
    """Print a formatted header"""
    print(f"\n{BOLD}{BLUE}{'='*60}{RESET}")
    print(f"{BOLD}{BLUE}{title}{RESET}")
    print(f"{BOLD}{BLUE}{'='*60}{RESET}\n")

def print_success(message: str):
    """Print success message"""
    print(f"{GREEN}✓ {message}{RESET}")

def print_warning(message: str):
    """Print warning message"""
    print(f"{YELLOW}⚠ {message}{RESET}")

def print_error(message: str):
    """Print error message"""
    print(f"{RED}✗ {message}{RESET}")

def check_file_exists(filepath: Path) -> bool:
    """Check if a file exists"""
    return filepath.exists() and filepath.is_file()

def analyze_component_imports(content: str) -> Dict[str, bool]:
    """Analyze which UI components are imported in a file"""
    components = {
        'Button': False,
        'Card': False,
        'Input': False,
        'Modal': False,
        'Dropdown': False,
        'LoadingSpinner': False,
        'Toast': False,
        'ErrorBoundary': False
    }
    
    # Check for component imports (including relative imports)
    import_patterns = [
        r"import\s+Button\s+from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/Button['\"]",
        r"import\s+(?:Card|\{[^}]*Card[^}]*\})[,\s].*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/Card['\"]",
        r"import\s+(?:Input|\{[^}]*(?:Input|Textarea)[^}]*\}).*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/Input['\"]",
        r"import\s+Modal.*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/Modal['\"]",
        r"import\s+Dropdown.*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/Dropdown['\"]",
        r"import\s+LoadingSpinner.*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/LoadingSpinner['\"]",
        r"import\s+.*\{.*useToast.*\}.*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/Toast['\"]",
        r"import\s+ErrorBoundary.*from\s+['\"](?:[@/]|\.\./)?(?:components/)?ui/ErrorBoundary['\"]"
    ]
    
    for i, pattern in enumerate(import_patterns):
        if re.search(pattern, content):
            component_name = list(components.keys())[i]
            components[component_name] = True
    
    return components

def analyze_component_usage(content: str) -> Dict[str, int]:
    """Count actual usage of components in JSX"""
    usage_patterns = {
        'Button': r'<Button[\s>]',
        'Card': r'<Card[\s>]',
        'Input': r'<Input[\s>]',
        'Modal': r'<Modal[\s>]',
        'Dropdown': r'<Dropdown[\s>]',
        'LoadingSpinner': r'<LoadingSpinner[\s>]',
        'Toast': r'toast\.',
        'ErrorBoundary': r'<ErrorBoundary[\s>]'
    }
    
    usage_counts = {}
    for component, pattern in usage_patterns.items():
        matches = re.findall(pattern, content)
        usage_counts[component] = len(matches)
    
    return usage_counts

def check_page_integration(page_path: Path, page_name: str) -> Tuple[bool, Dict]:
    """Check if a page properly integrates UI components"""
    if not check_file_exists(page_path):
        return False, {'error': 'File not found'}
    
    content = page_path.read_text()
    imports = analyze_component_imports(content)
    usage = analyze_component_usage(content)
    
    # Check for inline elements that should be replaced
    inline_patterns = {
        'button_elements': r'<button\s+className=',
        'div_cards': r'<div\s+className=.*(?:card|panel|box)',
        'input_elements': r'<input\s+',
        'textarea_elements': r'<textarea\s+'
    }
    
    inline_usage = {}
    for name, pattern in inline_patterns.items():
        matches = re.findall(pattern, content, re.IGNORECASE)
        inline_usage[name] = len(matches)
    
    return True, {
        'imports': imports,
        'usage': usage,
        'inline_usage': inline_usage
    }

def validate_integration():
    """Main validation function"""
    print_header("Phase 5.4: Component Integration Validation")
    
    # Get project root
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    frontend_dir = project_root / "frontend"
    
    # Define pages to check
    pages_to_check = {
        'Dashboard': frontend_dir / 'src' / 'pages' / 'Dashboard.tsx',
        'Chat': frontend_dir / 'src' / 'pages' / 'Chat.tsx',
        'Documents': frontend_dir / 'src' / 'pages' / 'Documents.tsx',
        'Memory': frontend_dir / 'src' / 'pages' / 'Memory.tsx',
        'Tools': frontend_dir / 'src' / 'pages' / 'Tools.tsx',
        'Settings': frontend_dir / 'src' / 'pages' / 'Settings.tsx',
        'Activity': frontend_dir / 'src' / 'pages' / 'Activity.tsx',
        'Help': frontend_dir / 'src' / 'pages' / 'Help.tsx',
        'Profile': frontend_dir / 'src' / 'pages' / 'Profile.tsx'
    }
    
    auth_components = {
        'LoginForm': frontend_dir / 'src' / 'components' / 'auth' / 'LoginForm.tsx',
        'RegisterForm': frontend_dir / 'src' / 'components' / 'auth' / 'RegisterForm.tsx'
    }
    
    # Check pages
    print(f"{BOLD}Checking Page Component Integration:{RESET}")
    integrated_pages = 0
    partial_pages = 0
    not_integrated_pages = 0
    
    for page_name, page_path in pages_to_check.items():
        exists, data = check_page_integration(page_path, page_name)
        
        if not exists:
            print_error(f"{page_name}: Not found")
            not_integrated_pages += 1
        else:
            imports = data['imports']
            usage = data['usage']
            inline = data['inline_usage']
            
            # Count imported components
            imported_count = sum(1 for v in imports.values() if v)
            used_count = sum(1 for v in usage.values() if v > 0)
            inline_count = sum(inline.values())
            
            if imported_count >= 3 and used_count >= 2 and inline_count <= 5:
                print_success(f"{page_name}: Fully integrated ({imported_count} components imported, {used_count} used)")
                integrated_pages += 1
            elif imported_count >= 1 or used_count >= 1:
                print_warning(f"{page_name}: Partially integrated ({imported_count} imported, {used_count} used, {inline_count} inline elements)")
                partial_pages += 1
            else:
                print_error(f"{page_name}: Not integrated ({inline_count} inline elements)")
                not_integrated_pages += 1
    
    # Check auth components
    print(f"\n{BOLD}Checking Auth Component Integration:{RESET}")
    auth_integrated = 0
    
    for comp_name, comp_path in auth_components.items():
        exists, data = check_page_integration(comp_path, comp_name)
        
        if not exists:
            print_error(f"{comp_name}: Not found")
        else:
            imports = data['imports']
            usage = data['usage']
            
            # Auth forms should use Input and Button at minimum
            if imports['Input'] and imports['Button'] and usage['Input'] > 0 and usage['Button'] > 0:
                print_success(f"{comp_name}: Properly integrated")
                auth_integrated += 1
            else:
                print_warning(f"{comp_name}: Needs integration")
    
    # Summary
    print_header("Integration Summary")
    
    total_pages = len(pages_to_check)
    total_auth = len(auth_components)
    
    print(f"Pages Integration Status:")
    print(f"  {GREEN}Fully Integrated: {integrated_pages}/{total_pages}{RESET}")
    print(f"  {YELLOW}Partially Integrated: {partial_pages}/{total_pages}{RESET}")
    print(f"  {RED}Not Integrated: {not_integrated_pages}/{total_pages}{RESET}")
    
    print(f"\nAuth Components:")
    print(f"  {GREEN}Integrated: {auth_integrated}/{total_auth}{RESET}")
    
    # Calculate overall score
    integration_score = (
        (integrated_pages * 100) + 
        (partial_pages * 50) + 
        (auth_integrated * 100)
    ) / ((total_pages + total_auth) * 100) * 100
    
    print(f"\n{BOLD}Overall Integration Score: {integration_score:.1f}%{RESET}")
    
    if integration_score >= 80:
        print_success("Excellent! Component integration is nearly complete.")
    elif integration_score >= 60:
        print_warning("Good progress! Some pages still need component integration.")
    else:
        print_error("More work needed on component integration.")
    
    # Specific recommendations
    if not_integrated_pages > 0 or partial_pages > 3:
        print(f"\n{BOLD}Recommendations:{RESET}")
        print("1. Replace inline HTML elements with reusable components")
        print("2. Use Button component instead of <button> tags")
        print("3. Use Card component for container elements")
        print("4. Use Input component for form fields")
        print("5. Add LoadingSpinner for async operations")
    
    return integration_score >= 60

if __name__ == "__main__":
    success = validate_integration()
    sys.exit(0 if success else 1)
