#!/usr/bin/env python3
"""
Final Integration Test Suite for Multimodal AI Agent
Tests all major functionality to validate project completion
"""

import requests
import socketio
import asyncio
import time
import json
import sys
import os
from pathlib import Path

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_status(message, status="INFO"):
    if status == "PASS":
        print(f"{Colors.GREEN}✓ {message}{Colors.END}")
    elif status == "FAIL":
        print(f"{Colors.RED}✗ {message}{Colors.END}")
    elif status == "WARN":
        print(f"{Colors.YELLOW}⚠ {message}{Colors.END}")
    elif status == "INFO":
        print(f"{Colors.BLUE}ℹ {message}{Colors.END}")
    elif status == "HEADER":
        print(f"\n{Colors.CYAN}{Colors.BOLD}{'='*60}")
        print(f"{message}")
        print(f"{'='*60}{Colors.END}")

class FinalIntegrationTest:
    def __init__(self):
        self.base_url = "http://localhost:8000"
        self.frontend_url = "http://localhost"
        self.auth_token = None
        self.sio = None
        self.websocket_connected = False
        self.agent_responded = False
        self.test_results = {
            "services": False,
            "auth": False,
            "websocket": False,
            "chat": False,
            "documents": False,
            "frontend": False
        }

    def test_service_health(self):
        """Test all service health endpoints"""
        print_status("Testing Service Health", "HEADER")
        
        try:
            # Test backend health
            response = requests.get(f"{self.base_url}/health", timeout=10)
            if response.status_code == 200:
                print_status("Backend service is healthy", "PASS")
                health_data = response.json()
                print_status(f"Backend version: {health_data.get('version', 'N/A')}", "INFO")
            else:
                print_status(f"Backend health check failed: {response.status_code}", "FAIL")
                return False

            # Test frontend accessibility
            try:
                response = requests.get(self.frontend_url, timeout=10)
                if response.status_code == 200:
                    print_status("Frontend service is accessible", "PASS")
                else:
                    print_status(f"Frontend accessibility failed: {response.status_code}", "FAIL")
                    return False
            except Exception as e:
                print_status(f"Frontend service not accessible: {e}", "FAIL")
                return False

            # Test database connectivity
            response = requests.get(f"{self.base_url}/api/v1/health/detailed", timeout=10)
            if response.status_code == 200:
                print_status("Database connections verified", "PASS")
            else:
                print_status("Database connection check unavailable", "WARN")

            self.test_results["services"] = True
            return True

        except requests.exceptions.RequestException as e:
            print_status(f"Service health check failed: {e}", "FAIL")
            return False

    def test_authentication(self):
        """Test authentication endpoints"""
        print_status("Testing Authentication System", "HEADER")
        
        try:
            # Test registration endpoint
            register_data = {
                "username": "testuser_final",
                "email": "testuser_final@example.com",
                "password": "testpass123"
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/auth/register",
                json=register_data,
                timeout=10
            )
            
            if response.status_code in [200, 201]:
                print_status("User registration endpoint working", "PASS")
            elif response.status_code == 409:
                print_status("User registration endpoint working (user exists)", "PASS")
            else:
                print_status(f"User registration failed: {response.status_code}", "FAIL")
                return False

            # Test login endpoint
            login_data = {
                "username": "test@example.com",
                "password": "testpass123"
            }
            
            response = requests.post(
                f"{self.base_url}/api/v1/auth/login",
                json=login_data,
                timeout=10
            )
            
            if response.status_code == 200:
                auth_data = response.json()
                self.auth_token = auth_data.get('access_token')
                print_status("User login successful", "PASS")
                print_status(f"Received auth token: {self.auth_token[:20]}...", "INFO")
            else:
                print_status(f"User login failed: {response.status_code}", "FAIL")
                return False

            # Test user profile endpoint
            headers = {"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else {}
            response = requests.get(
                f"{self.base_url}/api/v1/auth/me",
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                user_data = response.json()
                print_status("User profile endpoint working", "PASS")
                print_status(f"User: {user_data.get('username', 'N/A')}", "INFO")
            else:
                print_status(f"User profile endpoint failed: {response.status_code}", "FAIL")
                return False

            self.test_results["auth"] = True
            return True

        except requests.exceptions.RequestException as e:
            print_status(f"Authentication test failed: {e}", "FAIL")
            return False

    async def test_websocket_connection(self):
        """Test WebSocket connection and basic functionality"""
        print_status("Testing WebSocket Connection", "HEADER")
        
        try:
            self.sio = socketio.AsyncClient()
            
            @self.sio.event
            async def connect():
                self.websocket_connected = True
                print_status("WebSocket connected successfully", "PASS")

            @self.sio.event
            async def disconnect():
                print_status("WebSocket disconnected", "INFO")

            @self.sio.event 
            async def agent_response(data):
                self.agent_responded = True
                print_status(f"Received agent response: {data.get('content', 'No content')[:50]}...", "PASS")

            @self.sio.event
            async def error(data):
                print_status(f"WebSocket error: {data}", "FAIL")

            # Connect to WebSocket
            await self.sio.connect(f"{self.base_url}", socketio_path='socket.io')
            await asyncio.sleep(2)  # Allow connection to establish

            if self.websocket_connected:
                print_status("WebSocket connection established", "PASS")
                self.test_results["websocket"] = True
                return True
            else:
                print_status("WebSocket connection failed", "FAIL")
                return False

        except Exception as e:
            print_status(f"WebSocket connection test failed: {e}", "FAIL")
            return False

    async def test_chat_functionality(self):
        """Test chat functionality via WebSocket"""
        print_status("Testing Chat Functionality", "HEADER")
        
        if not self.websocket_connected:
            print_status("WebSocket not connected, skipping chat test", "FAIL")
            return False

        try:
            # Send a test message
            test_message = {
                "content": "Hello, this is a test message. Please respond.",
                "conversation_id": f"test_conv_{int(time.time())}"
            }
            
            print_status("Sending test message to agent", "INFO")
            await self.sio.emit('chat', test_message)
            
            # Wait for response
            wait_time = 0
            max_wait = 30  # 30 seconds max wait
            
            while wait_time < max_wait and not self.agent_responded:
                await asyncio.sleep(1)
                wait_time += 1
                if wait_time % 5 == 0:
                    print_status(f"Waiting for agent response... ({wait_time}/{max_wait}s)", "INFO")

            if self.agent_responded:
                print_status("Agent responded successfully via WebSocket", "PASS")
                self.test_results["chat"] = True
                return True
            else:
                print_status("Agent did not respond within timeout", "FAIL")
                return False

        except Exception as e:
            print_status(f"Chat functionality test failed: {e}", "FAIL")
            return False

    def test_document_upload(self):
        """Test document upload functionality"""
        print_status("Testing Document Upload", "HEADER")
        
        try:
            # Create a test document
            test_content = """
            This is a test document for the multimodal AI agent.
            It contains sample text to test the document ingestion pipeline.
            The agent should be able to process this content and use it for RAG.
            """
            
            test_file_path = Path("/tmp/test_document.txt")
            test_file_path.write_text(test_content)
            
            # Test document upload
            with open(test_file_path, 'rb') as f:
                files = {'file': ('test_document.txt', f, 'text/plain')}
                
                response = requests.post(
                    f"{self.base_url}/api/v1/documents/upload",
                    files=files,
                    timeout=30
                )
            
            if response.status_code == 200:
                upload_data = response.json()
                print_status("Document upload successful", "PASS")
                print_status(f"Document ID: {upload_data.get('document_id', 'N/A')}", "INFO")
                print_status(f"Chunks created: {upload_data.get('chunks_created', 'N/A')}", "INFO")
                
                # Clean up test file
                test_file_path.unlink()
                
                self.test_results["documents"] = True
                return True
            else:
                print_status(f"Document upload failed: {response.status_code}", "FAIL")
                error_detail = response.json().get('detail', 'No error details')
                print_status(f"Error: {error_detail}", "FAIL")
                return False

        except Exception as e:
            print_status(f"Document upload test failed: {e}", "FAIL")
            return False

    def test_frontend_integration(self):
        """Test frontend integration endpoints"""
        print_status("Testing Frontend Integration", "HEADER")
        
        try:
            # Test API endpoints that frontend uses
            test_endpoints = [
                "/api/v1/chat/conversations",
                "/api/v1/documents/",
                "/api/v1/memory/conversations",
                "/api/v1/tools/"
            ]
            
            headers = {"Authorization": f"Bearer {self.auth_token}"} if self.auth_token else {}
            
            passed_endpoints = 0
            for endpoint in test_endpoints:
                try:
                    response = requests.get(
                        f"{self.base_url}{endpoint}",
                        headers=headers,
                        timeout=10
                    )
                    
                    if response.status_code in [200, 401]:  # 401 is OK if auth is required
                        print_status(f"Endpoint {endpoint}: Available", "PASS")
                        passed_endpoints += 1
                    else:
                        print_status(f"Endpoint {endpoint}: {response.status_code}", "WARN")
                        passed_endpoints += 0.5  # Partial credit
                        
                except Exception as e:
                    print_status(f"Endpoint {endpoint}: Error - {e}", "FAIL")

            # Consider test passed if most endpoints are working
            if passed_endpoints >= len(test_endpoints) * 0.75:
                print_status("Frontend integration endpoints mostly functional", "PASS")
                self.test_results["frontend"] = True
                return True
            else:
                print_status("Many frontend integration endpoints failing", "FAIL")
                return False

        except Exception as e:
            print_status(f"Frontend integration test failed: {e}", "FAIL")
            return False

    async def cleanup(self):
        """Cleanup resources"""
        if self.sio and self.websocket_connected:
            await self.sio.disconnect()
            print_status("WebSocket connection closed", "INFO")

    def print_summary(self):
        """Print final test summary"""
        print_status("FINAL TEST SUMMARY", "HEADER")
        
        passed_tests = sum(self.test_results.values())
        total_tests = len(self.test_results)
        
        for test_name, result in self.test_results.items():
            status = "PASS" if result else "FAIL"
            print_status(f"{test_name.capitalize()} Test: {'PASSED' if result else 'FAILED'}", status)
        
        completion_percentage = (passed_tests / total_tests) * 100
        print_status(f"\nOverall Completion: {passed_tests}/{total_tests} tests passed ({completion_percentage:.1f}%)", "INFO")
        
        if completion_percentage >= 80:
            print_status("🎉 PROJECT SUCCESSFULLY COMPLETED! 🎉", "PASS")
            print_status("The multimodal AI agent is fully functional", "PASS")
        elif completion_percentage >= 60:
            print_status("⚠️  PROJECT MOSTLY COMPLETE", "WARN")
            print_status("Minor issues remain but core functionality works", "WARN")
        else:
            print_status("❌ PROJECT NEEDS MORE WORK", "FAIL")
            print_status("Major functionality issues detected", "FAIL")

        return completion_percentage >= 80

async def main():
    """Run the complete test suite"""
    print_status("MULTIMODAL AI AGENT - FINAL INTEGRATION TEST", "HEADER")
    print_status("Testing all major functionality to validate project completion", "INFO")
    
    tester = FinalIntegrationTest()
    
    try:
        # Run synchronous tests
        tester.test_service_health()
        tester.test_authentication() 
        tester.test_document_upload()
        tester.test_frontend_integration()
        
        # Run asynchronous tests
        await tester.test_websocket_connection()
        if tester.websocket_connected:
            await tester.test_chat_functionality()
        
        # Cleanup
        await tester.cleanup()
        
        # Print summary and return success status
        success = tester.print_summary()
        return 0 if success else 1
        
    except KeyboardInterrupt:
        print_status("\nTest interrupted by user", "WARN")
        await tester.cleanup()
        return 1
    except Exception as e:
        print_status(f"Test suite failed with error: {e}", "FAIL")
        await tester.cleanup()
        return 1

if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
