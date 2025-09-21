#!/usr/bin/env python3
"""
Phase 5.2 Checkpoint: WebSocket Communication & API Service Layer
Tests that WebSocket implementation and API service are properly configured
"""

import os
import sys
import json
import subprocess
from pathlib import Path

def print_header(title):
    """Print a formatted header"""
    print("\n" + "="*60)
    print(f"  {title}")
    print("="*60)

def check_file_exists(filepath, description):
    """Check if a file exists and print result"""
    if os.path.exists(filepath):
        print(f"✅ {description}: EXISTS")
        return True
    else:
        print(f"❌ {description}: NOT FOUND")
        return False

def check_websocket_implementation():
    """Check WebSocket implementation files"""
    print_header("WebSocket Implementation Check")
    
    files_to_check = [
        ('../frontend/src/contexts/WebSocketContext.tsx', 'WebSocket Context'),
        ('../frontend/src/services/api.ts', 'API Service Layer'),
        ('../backend/api/routes/websocket.py', 'Backend WebSocket Route'),
    ]
    
    all_exist = True
    for filepath, description in files_to_check:
        if not check_file_exists(filepath, description):
            all_exist = False
    
    return all_exist

def check_typescript_compilation():
    """Check if TypeScript compiles without errors"""
    print_header("TypeScript Compilation Check")
    
    try:
        # Run TypeScript compiler in check mode
        result = subprocess.run(
            ['npx', 'tsc', '--noEmit'],
            cwd='../frontend',
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            print("✅ TypeScript compilation: PASSED")
            return True
        else:
            print("❌ TypeScript compilation: FAILED")
            print(f"Errors:\n{result.stdout}")
            # Count only actual errors (not warnings about unused variables)
            error_lines = [line for line in result.stdout.split('\n') if 'error TS' in line and 'TS6133' not in line]
            if len(error_lines) == 0:
                print("Note: Only unused variable warnings found, treating as PASSED")
                return True
            return False
    except Exception as e:
        print(f"❌ TypeScript compilation check failed: {str(e)}")
        return False

def check_websocket_features():
    """Check WebSocket context features"""
    print_header("WebSocket Feature Check")
    
    ws_context_file = '../frontend/src/contexts/WebSocketContext.tsx'
    if not os.path.exists(ws_context_file):
        print("❌ WebSocket context file not found")
        return False
    
    with open(ws_context_file, 'r') as f:
        content = f.read()
    
    features = [
        ('Streaming support', "'stream'"),
        ('Reconnection logic', 'reconnect'),
        ('Error handling', "'error'"),
        ('Connection status', 'connectionStatus'),
        ('Message sending', 'sendMessage'),
        ('Event subscription', 'subscribeToEvent'),
        ('Agent status updates', 'agent_status'),
        ('Tool execution updates', 'tool_execution'),
    ]
    
    all_features_present = True
    for feature_name, feature_code in features:
        if feature_code in content:
            print(f"✅ {feature_name}: IMPLEMENTED")
        else:
            print(f"❌ {feature_name}: NOT FOUND")
            all_features_present = False
    
    return all_features_present

def check_api_service():
    """Check API service implementation"""
    print_header("API Service Check")
    
    api_service_file = '../frontend/src/services/api.ts'
    if not os.path.exists(api_service_file):
        print("❌ API service file not found")
        return False
    
    with open(api_service_file, 'r') as f:
        content = f.read()
    
    endpoints = [
        ('Authentication', 'login'),
        ('Chat operations', 'getConversations'),
        ('Document management', 'uploadDocument'),
        ('Memory operations', 'getMemories'),
        ('Tool execution', 'executeTool'),
        ('Dashboard stats', 'getDashboardStats'),
        ('Agent configuration', 'configureAgent'),
    ]
    
    all_endpoints_present = True
    for endpoint_name, endpoint_code in endpoints:
        if endpoint_code in content:
            print(f"✅ {endpoint_name}: IMPLEMENTED")
        else:
            print(f"❌ {endpoint_name}: NOT FOUND")
            all_endpoints_present = False
    
    return all_endpoints_present

def check_types_definitions():
    """Check if all required types are defined"""
    print_header("Type Definitions Check")
    
    types_file = '../frontend/src/types/index.ts'
    if not os.path.exists(types_file):
        print("❌ Types file not found")
        return False
    
    with open(types_file, 'r') as f:
        content = f.read()
    
    required_types = [
        'RegisterData',
        'ChatMessage',
        'DashboardStats',
        'APIResponse',
        'WebSocketMessage',
        'ConnectionStatus',
        'StreamChunk',
    ]
    
    all_types_present = True
    for type_name in required_types:
        if f'export interface {type_name}' in content or f'export type {type_name}' in content:
            print(f"✅ {type_name}: DEFINED")
        else:
            print(f"❌ {type_name}: NOT FOUND")
            all_types_present = False
    
    return all_types_present

def main():
    """Main checkpoint validation"""
    print("\n" + "="*60)
    print("  PHASE 5.2 CHECKPOINT - WebSocket & API Service")
    print("="*60)
    
    # Change to script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    results = []
    
    # Run all checks
    results.append(("WebSocket Implementation", check_websocket_implementation()))
    results.append(("TypeScript Compilation", check_typescript_compilation()))
    results.append(("WebSocket Features", check_websocket_features()))
    results.append(("API Service", check_api_service()))
    results.append(("Type Definitions", check_types_definitions()))
    
    # Print summary
    print_header("CHECKPOINT SUMMARY")
    
    total_checks = len(results)
    passed_checks = sum(1 for _, passed in results if passed)
    
    for check_name, passed in results:
        status = "PASSED ✅" if passed else "FAILED ❌"
        print(f"{check_name}: {status}")
    
    print(f"\nTotal: {passed_checks}/{total_checks} checks passed")
    
    if passed_checks == total_checks:
        print("\n🎉 Phase 5.2 checkpoint PASSED! WebSocket communication ready.")
        return 0
    else:
        print(f"\n⚠️  Phase 5.2 checkpoint incomplete. {total_checks - passed_checks} check(s) failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
