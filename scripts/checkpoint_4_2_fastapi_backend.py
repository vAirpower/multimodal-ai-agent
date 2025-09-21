#!/usr/bin/env python3
"""
Checkpoint 4.2: FastAPI Backend Verification
Validates all API components, middleware, and routes are properly implemented
"""

import sys
import os
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Tuple

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ANSI color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
ENDC = '\033[0m'
BOLD = '\033[1m'

def print_header(text: str):
    """Print formatted header"""
    print(f"\n{BOLD}{BLUE}{'='*60}{ENDC}")
    print(f"{BOLD}{BLUE}{text:^60}{ENDC}")
    print(f"{BOLD}{BLUE}{'='*60}{ENDC}")

def print_success(text: str):
    """Print success message"""
    print(f"{GREEN}✓{ENDC} {text}")

def print_error(text: str):
    """Print error message"""
    print(f"{RED}✗{ENDC} {text}")

def print_warning(text: str):
    """Print warning message"""
    print(f"{YELLOW}⚠{ENDC} {text}")

def print_info(text: str):
    """Print info message"""
    print(f"{BLUE}ℹ{ENDC} {text}")

def check_api_structure() -> Tuple[bool, List[str]]:
    """Check if API directory structure exists"""
    print_header("Checking API Directory Structure")
    
    required_dirs = [
        "backend/api",
        "backend/api/routes"
    ]
    
    missing = []
    for dir_path in required_dirs:
        full_path = Path(dir_path)
        if full_path.exists():
            print_success(f"Directory exists: {dir_path}")
        else:
            print_error(f"Directory missing: {dir_path}")
            missing.append(dir_path)
    
    return len(missing) == 0, missing

def check_api_models() -> Tuple[bool, List[str]]:
    """Check if API models can be imported"""
    print_header("Checking API Models")
    
    errors = []
    
    try:
        from backend.api import models
        print_success("API models module imported")
        
        # Check specific model classes
        required_models = [
            'MessageRole', 'MessageType', 'ExecutionMode', 'AgentStatus',
            'Message', 'AgentQuery', 'AgentResponse',
            'ChatMessage', 'ChatRequest', 'ChatResponse',
            'DocumentUpload', 'DocumentResponse',
            'MemoryCreate', 'MemoryUpdate', 'MemoryResponse',
            'ToolExecute', 'ToolResponse',
            'UserCreate', 'UserLogin', 'Token', 'User'
        ]
        
        for model_name in required_models:
            if hasattr(models, model_name):
                print_success(f"  Model found: {model_name}")
            else:
                error = f"Model missing: {model_name}"
                print_error(f"  {error}")
                errors.append(error)
                
    except Exception as e:
        error = f"Failed to import API models: {e}"
        print_error(error)
        errors.append(error)
    
    return len(errors) == 0, errors

def check_middleware() -> Tuple[bool, List[str]]:
    """Check if middleware components can be imported"""
    print_header("Checking Middleware Components")
    
    errors = []
    
    try:
        from backend.api import middleware
        print_success("Middleware module imported")
        
        # Check middleware classes
        required_middleware = [
            'RequestIDMiddleware',
            'LoggingMiddleware',
            'RateLimitMiddleware',
            'AuthenticationMiddleware',
            'SessionMiddleware',
            'AuthUtils'
        ]
        
        for middleware_name in required_middleware:
            if hasattr(middleware, middleware_name):
                print_success(f"  Middleware found: {middleware_name}")
            else:
                error = f"Middleware missing: {middleware_name}"
                print_error(f"  {error}")
                errors.append(error)
                
        # Test AuthUtils methods
        auth_utils = middleware.AuthUtils()
        
        # Test password hashing
        test_password = "test123"
        hashed = auth_utils.hash_password(test_password)
        if auth_utils.verify_password(test_password, hashed):
            print_success("  Password hashing/verification working")
        else:
            error = "Password verification failed"
            print_error(f"  {error}")
            errors.append(error)
            
        # Test token creation (without actual secret)
        token = auth_utils.create_access_token({"sub": "test_user"})
        if token:
            print_success("  Token creation working")
        else:
            error = "Token creation failed"
            print_error(f"  {error}")
            errors.append(error)
            
    except Exception as e:
        error = f"Failed to import middleware: {e}"
        print_error(error)
        errors.append(error)
    
    return len(errors) == 0, errors

def check_routes() -> Tuple[bool, List[str]]:
    """Check if all route modules can be imported"""
    print_header("Checking API Routes")
    
    errors = []
    
    route_modules = [
        'agent', 'chat', 'document', 'memory', 'tool', 'auth', 'websocket'
    ]
    
    for module_name in route_modules:
        try:
            module = __import__(f'backend.api.routes.{module_name}', fromlist=['router'])
            if hasattr(module, 'router'):
                print_success(f"Route module imported: {module_name}")
                
                # Check for key endpoints
                if module_name == 'agent':
                    has_query = any('/query' in str(route.path) for route in module.router.routes)
                    if has_query:
                        print_success(f"    Found /query endpoint")
                    else:
                        print_warning(f"    Missing /query endpoint")
                        
                elif module_name == 'auth':
                    has_login = any('/login' in str(route.path) for route in module.router.routes)
                    if has_login:
                        print_success(f"    Found /login endpoint")
                    else:
                        print_warning(f"    Missing /login endpoint")
                        
            else:
                error = f"Route module {module_name} missing 'router' attribute"
                print_error(error)
                errors.append(error)
                
        except Exception as e:
            error = f"Failed to import route module {module_name}: {e}"
            print_error(error)
            errors.append(error)
    
    return len(errors) == 0, errors

def check_fastapi_app() -> Tuple[bool, List[str]]:
    """Check if FastAPI app can be imported and initialized"""
    print_header("Checking FastAPI Application")
    
    errors = []
    
    try:
        from backend.api import app as api_app
        print_success("API app module imported")
        
        # Check for FastAPI instance
        if hasattr(api_app, 'app'):
            from fastapi import FastAPI
            if isinstance(api_app.app, FastAPI):
                print_success("FastAPI instance found")
                
                # Check app configuration
                if api_app.app.title:
                    print_success(f"  App title: {api_app.app.title}")
                    
                # Count registered routes
                routes = len(api_app.app.routes)
                print_success(f"  Registered routes: {routes}")
                
            else:
                error = "app is not a FastAPI instance"
                print_error(error)
                errors.append(error)
        else:
            error = "FastAPI app instance not found"
            print_error(error)
            errors.append(error)
            
    except Exception as e:
        error = f"Failed to import FastAPI app: {e}"
        print_error(error)
        errors.append(error)
    
    return len(errors) == 0, errors

async def test_app_startup() -> Tuple[bool, List[str]]:
    """Test if the FastAPI app can start up"""
    print_header("Testing App Startup")
    
    errors = []
    
    try:
        from backend.api.app import app
        from fastapi.testclient import TestClient
        
        # Create test client
        with TestClient(app) as client:
            print_success("Test client created")
            
            # Test health check endpoint
            response = client.get("/health")
            if response.status_code == 200:
                print_success(f"Health check successful: {response.json()}")
            else:
                error = f"Health check failed with status {response.status_code}"
                print_error(error)
                errors.append(error)
                
            # Test API docs endpoint
            response = client.get("/docs")
            if response.status_code == 200:
                print_success("API docs endpoint accessible")
            else:
                print_warning("API docs endpoint not accessible (might be disabled)")
                
    except Exception as e:
        error = f"Failed to test app startup: {e}"
        print_error(error)
        errors.append(error)
    
    return len(errors) == 0, errors

def check_dependencies() -> Tuple[bool, List[str]]:
    """Check if all required FastAPI dependencies are installed"""
    print_header("Checking FastAPI Dependencies")
    
    errors = []
    required_packages = [
        ('fastapi', 'FastAPI framework'),
        ('uvicorn', 'ASGI server'),
        ('pydantic', 'Data validation'),
        ('python-jose', 'JWT handling'),
        ('python-multipart', 'Form data handling'),
        ('passlib', 'Password hashing'),
        ('bcrypt', 'Bcrypt for passlib'),
        ('httpx', 'HTTP client for testing'),
    ]
    
    for package, description in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print_success(f"{package}: {description}")
        except ImportError:
            error = f"Missing package: {package} ({description})"
            print_error(error)
            errors.append(error)
    
    return len(errors) == 0, errors

def check_environment() -> Tuple[bool, List[str]]:
    """Check for required environment configuration"""
    print_header("Checking Environment Configuration")
    
    warnings = []
    
    # Check for .env file
    env_file = Path('.env')
    if env_file.exists():
        print_success(".env file exists")
        
        # Check for required variables (without exposing values)
        required_vars = [
            'SECRET_KEY',
            'JWT_ALGORITHM',
            'JWT_EXPIRATION_MINUTES'
        ]
        
        with open(env_file, 'r') as f:
            env_content = f.read()
            
        for var in required_vars:
            if var in env_content:
                print_success(f"  {var} configured")
            else:
                warning = f"{var} not found in .env"
                print_warning(f"  {warning}")
                warnings.append(warning)
    else:
        print_warning(".env file not found - using defaults")
        warnings.append(".env file missing")
    
    return len(warnings) == 0, warnings

def main():
    """Main checkpoint verification function"""
    print_header("CHECKPOINT 4.2: FastAPI Backend Verification")
    print_info("Validating all API components are properly implemented")
    
    all_passed = True
    all_errors = []
    all_warnings = []
    
    # Run checks
    checks = [
        ("API Structure", check_api_structure),
        ("Dependencies", check_dependencies),
        ("API Models", check_api_models),
        ("Middleware", check_middleware),
        ("Routes", check_routes),
        ("FastAPI App", check_fastapi_app),
        ("Environment", check_environment),
    ]
    
    for check_name, check_func in checks:
        passed, issues = check_func()
        if not passed:
            all_passed = False
            all_errors.extend(issues)
    
    # Run async test
    print("\nRunning async tests...")
    passed, issues = asyncio.run(test_app_startup())
    if not passed:
        all_passed = False
        all_errors.extend(issues)
    
    # Summary
    print_header("VERIFICATION SUMMARY")
    
    if all_passed:
        print(f"\n{GREEN}{BOLD}✓ ALL CHECKS PASSED!{ENDC}")
        print(f"{GREEN}FastAPI backend is fully implemented and ready.{ENDC}")
        
        print(f"\n{BOLD}Next Steps:{ENDC}")
        print("1. Configure environment variables in .env file")
        print("2. Start the API server:")
        print("   cd /Users/abluhm/AI_Projects/multimodal-ai-agent")
        print("   source venv/bin/activate")
        print("   uvicorn backend.api.app:app --reload --host 0.0.0.0 --port 8000")
        print("3. Access API documentation at http://localhost:8000/docs")
        print("4. Proceed to Phase 5.1: React Frontend")
        
    else:
        print(f"\n{RED}{BOLD}✗ VERIFICATION FAILED{ENDC}")
        print(f"{RED}Found {len(all_errors)} error(s){ENDC}")
        
        if all_errors:
            print(f"\n{BOLD}Errors to fix:{ENDC}")
            for i, error in enumerate(all_errors, 1):
                print(f"  {i}. {error}")
                
    if all_warnings:
        print(f"\n{YELLOW}{BOLD}Warnings:{ENDC}")
        for warning in all_warnings:
            print(f"  - {warning}")
    
    # Save results
    results = {
        "checkpoint": "4.2",
        "name": "FastAPI Backend",
        "passed": all_passed,
        "errors": all_errors,
        "warnings": all_warnings
    }
    
    results_file = Path("checkpoint_4_2_results.json")
    with open(results_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n{BLUE}Results saved to {results_file}{ENDC}")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())
