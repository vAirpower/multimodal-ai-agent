#!/usr/bin/env python3
"""
System Health Check Script
Validates the current state of the multimodal AI agent system
Author: Senior AI Engineer
Date: 2025-08-27
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Any


class SystemHealthCheck:
    """Comprehensive system health checker with detailed reporting."""
    
    def __init__(self, project_root: Path = None):
        """
        Initialize health checker.
        
        Args:
            project_root: Root directory of the project
        """
        self.project_root = project_root or Path(__file__).parent.parent
        self.checkpoint_dir = self.project_root / ".checkpoints"
        self.results = {
            "timestamp": datetime.now().isoformat(),
            "checks": {},
            "issues": [],
            "warnings": [],
            "status": "healthy"
        }
        
    def check_directories(self) -> bool:
        """
        Check if all required directories exist.
        
        Returns:
            bool: True if all directories exist
        """
        print("Checking directory structure...")
        
        required_dirs = [
            "backend/agents",
            "backend/memory",
            "backend/ingestion",
            "backend/retrieval",
            "backend/tools",
            "backend/llm",
            "backend/api",
            "backend/config",
            "backend/security",
            "backend/utils",
            "frontend/src/components",
            "frontend/src/services",
            "data/documents",
            "data/embeddings",
            "data/graph",
            ".checkpoints",
            ".recovery",
            "tests/unit",
            "tests/integration",
            "scripts",
            "docs",
            "logs"
        ]
        
        missing_dirs = []
        for dir_path in required_dirs:
            full_path = self.project_root / dir_path
            if not full_path.exists():
                missing_dirs.append(dir_path)
                
        if missing_dirs:
            self.results["issues"].append(f"Missing directories: {', '.join(missing_dirs)}")
            print(f"  ✗ Missing {len(missing_dirs)} directories")
            return False
        else:
            print("  ✓ All directories present")
            return True
            
    def check_files(self) -> bool:
        """
        Check if critical files exist.
        
        Returns:
            bool: True if all critical files exist
        """
        print("Checking critical files...")
        
        critical_files = [
            "PROJECT_STATE.yaml",
            "requirements-base.txt",
            "requirements-dev.txt",
            ".env.example",
            "README.md",
            ".gitignore",
            "ERROR_LOG.md",
            "docs/ARCHITECTURE.md",
            "docs/CONTINUATION_GUIDE.md",
            ".recovery/RECOVERY_GUIDE.md"
        ]
        
        missing_files = []
        for file_path in critical_files:
            full_path = self.project_root / file_path
            if not full_path.exists():
                missing_files.append(file_path)
                
        if missing_files:
            self.results["issues"].append(f"Missing files: {', '.join(missing_files)}")
            print(f"  ✗ Missing {len(missing_files)} files")
            return False
        else:
            print("  ✓ All critical files present")
            return True
            
    def check_dependencies(self) -> bool:
        """
        Check if virtual environment exists and dependencies are installed.
        
        Returns:
            bool: True if dependencies are properly set up
        """
        print("Checking dependencies...")
        
        venv_path = self.project_root / "venv"
        
        if not venv_path.exists():
            self.results["issues"].append("Virtual environment not found")
            print("  ✗ Virtual environment not found")
            return False
            
        # Check for pip in venv
        if sys.platform == "win32":
            pip_path = venv_path / "Scripts" / "pip"
            python_path = venv_path / "Scripts" / "python"
        else:
            pip_path = venv_path / "bin" / "pip"
            python_path = venv_path / "bin" / "python"
            
        if not pip_path.exists():
            self.results["issues"].append("Pip not found in virtual environment")
            print("  ✗ Pip not found in virtual environment")
            return False
            
        # Check if lock file exists (indicates dependencies were installed)
        lock_file = self.project_root / "requirements-lock.txt"
        if not lock_file.exists():
            self.results["warnings"].append("requirements-lock.txt not found - dependencies may not be installed")
            print("  ⚠ Dependencies may not be installed")
            return False
            
        print("  ✓ Virtual environment configured")
        return True
        
    def check_configuration(self) -> bool:
        """
        Check if configuration files are properly set up.
        
        Returns:
            bool: True if configuration is ready
        """
        print("Checking configuration...")
        
        env_file = self.project_root / ".env"
        env_example = self.project_root / ".env.example"
        
        if not env_file.exists():
            if env_example.exists():
                self.results["warnings"].append(".env file not created - copy from .env.example")
                print("  ⚠ .env file not created (use .env.example as template)")
            else:
                self.results["issues"].append(".env and .env.example both missing")
                print("  ✗ Configuration files missing")
                return False
        else:
            # Check if API keys are configured
            with open(env_file, 'r') as f:
                content = f.read()
                if 'your_' in content.lower():
                    self.results["warnings"].append("API keys may not be configured in .env")
                    print("  ⚠ API keys may need configuration")
                else:
                    print("  ✓ Configuration file exists")
                    
        return True
        
    def check_checkpoints(self) -> Dict[str, Any]:
        """
        Check status of all checkpoints.
        
        Returns:
            Dict with checkpoint statuses
        """
        print("Checking checkpoints...")
        
        checkpoint_files = list(self.checkpoint_dir.glob("*.json")) if self.checkpoint_dir.exists() else []
        
        checkpoint_status = {}
        
        for checkpoint_file in checkpoint_files:
            with open(checkpoint_file, 'r') as f:
                data = json.load(f)
                checkpoint_id = data.get("checkpoint_id", "unknown")
                checkpoint_status[checkpoint_id] = {
                    "name": data.get("name", "Unknown"),
                    "status": data.get("status", "unknown"),
                    "timestamp": data.get("timestamp", "unknown"),
                    "errors": len(data.get("errors", []))
                }
                
        # Known checkpoints
        known_checkpoints = ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3", "3.1", "3.2", "4.1", "4.2"]
        
        for cp_id in known_checkpoints:
            if cp_id in checkpoint_status:
                status = checkpoint_status[cp_id]["status"]
                if status == "completed":
                    print(f"  ✓ Checkpoint {cp_id}: Completed")
                elif status == "partial":
                    print(f"  ⚠ Checkpoint {cp_id}: Partial")
                else:
                    print(f"  ✗ Checkpoint {cp_id}: {status}")
            else:
                if cp_id.startswith("1"):
                    print(f"  ✗ Checkpoint {cp_id}: Not started")
                else:
                    print(f"  - Checkpoint {cp_id}: Not started")
                    
        return checkpoint_status
        
    def check_git_status(self) -> bool:
        """
        Check if git repository is initialized and clean.
        
        Returns:
            bool: True if git is properly set up
        """
        print("Checking git repository...")
        
        git_dir = self.project_root / ".git"
        
        if not git_dir.exists():
            self.results["warnings"].append("Git repository not initialized")
            print("  ⚠ Git not initialized")
            return False
            
        # Try to check git status
        try:
            import subprocess
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                if result.stdout.strip():
                    uncommitted_files = len(result.stdout.strip().split('\n'))
                    self.results["warnings"].append(f"{uncommitted_files} uncommitted changes")
                    print(f"  ⚠ {uncommitted_files} uncommitted changes")
                else:
                    print("  ✓ Git repository clean")
                return True
            else:
                print("  ⚠ Could not check git status")
                return False
                
        except Exception as e:
            self.results["warnings"].append(f"Git check failed: {str(e)}")
            print("  ⚠ Could not check git status")
            return False
            
    def check_services(self) -> Dict[str, bool]:
        """
        Check if required services are running.
        
        Returns:
            Dict mapping service names to their status
        """
        print("Checking external services...")
        
        services = {}
        
        # Check Neo4j
        try:
            from neo4j import GraphDatabase
            uri = "bolt://localhost:7687"
            driver = GraphDatabase.driver(uri, auth=("neo4j", "password"))
            driver.verify_connectivity()
            driver.close()
            services["neo4j"] = True
            print("  ✓ Neo4j: Running")
        except:
            services["neo4j"] = False
            self.results["warnings"].append("Neo4j not accessible")
            print("  ✗ Neo4j: Not running")
            
        # Check if ChromaDB can be imported (local mode)
        try:
            import chromadb
            services["chromadb"] = True
            print("  ✓ ChromaDB: Available")
        except:
            services["chromadb"] = False
            self.results["warnings"].append("ChromaDB not available")
            print("  ✗ ChromaDB: Not available")
            
        return services
        
    def generate_report(self) -> None:
        """Generate and save health check report."""
        
        report_file = self.checkpoint_dir / "health_check.json"
        self.checkpoint_dir.mkdir(parents=True, exist_ok=True)
        
        # Determine overall status
        if self.results["issues"]:
            self.results["status"] = "critical"
        elif self.results["warnings"]:
            self.results["status"] = "warning"
        else:
            self.results["status"] = "healthy"
            
        # Save report
        with open(report_file, 'w') as f:
            json.dump(self.results, f, indent=2)
            
        print(f"\n✓ Health report saved: {report_file}")
        
    def print_summary(self) -> None:
        """Print summary of health check results."""
        
        print("\n" + "=" * 60)
        print("HEALTH CHECK SUMMARY")
        print("=" * 60)
        
        status_emoji = {
            "healthy": "✅",
            "warning": "⚠️",
            "critical": "❌"
        }
        
        print(f"\nOverall Status: {status_emoji[self.results['status']]} {self.results['status'].upper()}")
        
        if self.results["issues"]:
            print(f"\n❌ Critical Issues ({len(self.results['issues'])}):")
            for issue in self.results["issues"]:
                print(f"  - {issue}")
                
        if self.results["warnings"]:
            print(f"\n⚠️  Warnings ({len(self.results['warnings'])}):")
            for warning in self.results["warnings"]:
                print(f"  - {warning}")
                
        if self.results["status"] == "healthy":
            print("\n✅ System is healthy and ready for development!")
            
        print("\n" + "=" * 60)
        
    def run_all_checks(self) -> bool:
        """
        Run all health checks.
        
        Returns:
            bool: True if system is healthy
        """
        print("=" * 60)
        print("SYSTEM HEALTH CHECK")
        print("=" * 60)
        print()
        
        # Run checks
        self.results["checks"]["directories"] = self.check_directories()
        self.results["checks"]["files"] = self.check_files()
        self.results["checks"]["dependencies"] = self.check_dependencies()
        self.results["checks"]["configuration"] = self.check_configuration()
        self.results["checks"]["checkpoints"] = self.check_checkpoints()
        self.results["checks"]["git"] = self.check_git_status()
        self.results["checks"]["services"] = self.check_services()
        
        # Generate report
        self.generate_report()
        
        # Print summary
        self.print_summary()
        
        return self.results["status"] == "healthy"


def main():
    """Main entry point."""
    health_check = SystemHealthCheck()
    
    is_healthy = health_check.run_all_checks()
    
    # Exit with appropriate code
    sys.exit(0 if is_healthy else 1)
    

if __name__ == "__main__":
    main()
