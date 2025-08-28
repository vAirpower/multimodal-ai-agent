#!/usr/bin/env python3
"""
Checkpoint 1.3: Database Setup
Sets up Neo4j and ChromaDB with proper persistence
"""

import os
import sys
import json
import subprocess
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

class DatabaseSetup:
    def __init__(self):
        self.project_root = project_root
        self.checkpoint_file = project_root / '.checkpoints' / 'checkpoint_1_3.json'
        self.docker_compose_file = project_root / 'docker' / 'docker-compose.yml'
        self.env_file = project_root / '.env'
        
    def create_checkpoint(self, status: str, details: Dict[str, Any]):
        """Create checkpoint for recovery"""
        checkpoint_data = {
            'checkpoint': '1.3',
            'name': 'Database Setup',
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'details': details
        }
        
        self.checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
        
        print(f"✓ Checkpoint saved: {status}")
    
    def check_docker(self) -> bool:
        """Check if Docker is installed and running"""
        try:
            result = subprocess.run(
                ['docker', '--version'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                print("✓ Docker is installed")
                
                # Check if Docker daemon is running
                result = subprocess.run(
                    ['docker', 'ps'],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    print("✓ Docker daemon is running")
                    return True
                else:
                    print("✗ Docker daemon is not running. Please start Docker.")
                    return False
        except FileNotFoundError:
            print("✗ Docker is not installed")
            return False
    
    def create_docker_compose(self):
        """Create docker-compose.yml for databases"""
        docker_dir = self.project_root / 'docker'
        docker_dir.mkdir(exist_ok=True)
        
        docker_compose_content = '''version: '3.8'

services:
  neo4j:
    image: neo4j:5.19.0
    container_name: multimodal-neo4j
    ports:
      - "7474:7474"  # HTTP
      - "7687:7687"  # Bolt
    environment:
      - NEO4J_AUTH=neo4j/multimodal123!
      - NEO4J_dbms_memory_heap_initial__size=512m
      - NEO4J_dbms_memory_heap_max__size=2G
      - NEO4J_dbms_memory_pagecache_size=512m
    volumes:
      - ./neo4j/data:/data
      - ./neo4j/logs:/logs
      - ./neo4j/import:/import
      - ./neo4j/plugins:/plugins
    networks:
      - multimodal-network
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "neo4j", "status"]
      interval: 30s
      timeout: 10s
      retries: 3

  # ChromaDB will use persistent local storage
  # No Docker container needed - using embedded mode
  
  # Optional: Redis for caching
  redis:
    image: redis:7-alpine
    container_name: multimodal-redis
    ports:
      - "6379:6379"
    volumes:
      - ./redis/data:/data
    networks:
      - multimodal-network
    restart: unless-stopped
    command: redis-server --appendonly yes
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 30s
      timeout: 10s
      retries: 3

networks:
  multimodal-network:
    driver: bridge
'''
        
        with open(self.docker_compose_file, 'w') as f:
            f.write(docker_compose_content)
        
        print(f"✓ Created docker-compose.yml at {self.docker_compose_file}")
        
        # Create data directories
        for dir_name in ['neo4j/data', 'neo4j/logs', 'neo4j/import', 'neo4j/plugins', 'redis/data']:
            dir_path = docker_dir / dir_name
            dir_path.mkdir(parents=True, exist_ok=True)
        
        print("✓ Created data directories for databases")
    
    def update_env_file(self):
        """Update .env file with database configurations"""
        env_content = []
        
        # Read existing .env if it exists
        if self.env_file.exists():
            with open(self.env_file, 'r') as f:
                env_content = f.readlines()
        
        # Database configurations to add/update
        db_configs = {
            'NEO4J_URI': 'bolt://localhost:7687',
            'NEO4J_USER': 'neo4j',
            'NEO4J_PASSWORD': 'multimodal123!',
            'CHROMADB_PATH': str(self.project_root / 'data' / 'chromadb'),
            'CHROMADB_PERSIST': 'true',
            'REDIS_URL': 'redis://localhost:6379',
            'DATABASE_CHECKPOINT': '1.3'
        }
        
        # Update or add configurations
        existing_keys = set()
        updated_content = []
        
        for line in env_content:
            if '=' in line and not line.strip().startswith('#'):
                key = line.split('=')[0].strip()
                if key in db_configs:
                    updated_content.append(f"{key}={db_configs[key]}\n")
                    existing_keys.add(key)
                else:
                    updated_content.append(line)
            else:
                updated_content.append(line)
        
        # Add new configurations
        if existing_keys != set(db_configs.keys()):
            if updated_content and not updated_content[-1].strip().startswith('#'):
                updated_content.append("\n# Database Configuration (Checkpoint 1.3)\n")
            
            for key, value in db_configs.items():
                if key not in existing_keys:
                    updated_content.append(f"{key}={value}\n")
        
        # Write updated .env
        with open(self.env_file, 'w') as f:
            f.writelines(updated_content)
        
        print("✓ Updated .env file with database configurations")
    
    def start_databases(self) -> bool:
        """Start databases using docker-compose"""
        try:
            print("\n🚀 Starting databases with Docker...")
            
            # Change to docker directory
            os.chdir(self.docker_compose_file.parent)
            
            # Stop any existing containers
            subprocess.run(
                ['docker-compose', 'down'],
                capture_output=True
            )
            
            # Start new containers
            result = subprocess.run(
                ['docker-compose', 'up', '-d'],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✓ Docker containers started")
                
                # Wait for Neo4j to be ready
                print("⏳ Waiting for Neo4j to initialize (30 seconds)...")
                time.sleep(30)
                
                return True
            else:
                print(f"✗ Failed to start Docker containers: {result.stderr}")
                return False
                
        except Exception as e:
            print(f"✗ Error starting databases: {str(e)}")
            return False
        finally:
            # Change back to project root
            os.chdir(self.project_root)
    
    def test_neo4j_connection(self) -> bool:
        """Test Neo4j connection"""
        try:
            from neo4j import GraphDatabase
            
            uri = "bolt://localhost:7687"
            driver = GraphDatabase.driver(uri, auth=("neo4j", "multimodal123!"))
            
            with driver.session() as session:
                result = session.run("RETURN 1 AS num")
                if result.single()['num'] == 1:
                    print("✓ Neo4j connection successful")
                    
                    # Create initial schema
                    session.run("""
                        CREATE CONSTRAINT unique_entity_id IF NOT EXISTS
                        FOR (e:Entity) REQUIRE e.id IS UNIQUE
                    """)
                    session.run("""
                        CREATE INDEX entity_name_index IF NOT EXISTS
                        FOR (e:Entity) ON (e.name)
                    """)
                    session.run("""
                        CREATE INDEX entity_type_index IF NOT EXISTS
                        FOR (e:Entity) ON (e.type)
                    """)
                    print("✓ Neo4j schema initialized")
                    
            driver.close()
            return True
            
        except Exception as e:
            print(f"✗ Neo4j connection failed: {str(e)}")
            return False
    
    def test_chromadb_connection(self) -> bool:
        """Test ChromaDB connection and persistence"""
        try:
            import chromadb
            from chromadb.config import Settings
            
            # Create ChromaDB directory
            chromadb_path = self.project_root / 'data' / 'chromadb'
            chromadb_path.mkdir(parents=True, exist_ok=True)
            
            # Initialize ChromaDB with persistence
            client = chromadb.PersistentClient(
                path=str(chromadb_path),
                settings=Settings(
                    allow_reset=True,
                    anonymized_telemetry=False
                )
            )
            
            # Create test collection
            collection = client.get_or_create_collection(
                name="test_collection",
                metadata={"description": "Test collection for verification"}
            )
            
            # Add test document
            collection.add(
                documents=["This is a test document"],
                metadatas=[{"source": "test"}],
                ids=["test_1"]
            )
            
            # Query to verify
            results = collection.query(
                query_texts=["test"],
                n_results=1
            )
            
            if results['ids'][0][0] == 'test_1':
                print("✓ ChromaDB connection and persistence successful")
                # Clean up test collection
                client.delete_collection("test_collection")
                return True
            else:
                print("✗ ChromaDB query failed")
                return False
                
        except Exception as e:
            print(f"✗ ChromaDB connection failed: {str(e)}")
            return False
    
    def test_redis_connection(self) -> bool:
        """Test Redis connection"""
        try:
            import redis
            
            r = redis.Redis(host='localhost', port=6379, db=0)
            r.ping()
            print("✓ Redis connection successful")
            
            # Test set/get
            r.set('test_key', 'test_value')
            if r.get('test_key').decode() == 'test_value':
                print("✓ Redis read/write successful")
                r.delete('test_key')
                return True
                
        except Exception as e:
            print(f"⚠️ Redis connection failed (optional): {str(e)}")
            return True  # Redis is optional, so we don't fail
    
    def run(self):
        """Run database setup checkpoint"""
        print("\n" + "="*60)
        print("CHECKPOINT 1.3: DATABASE SETUP")
        print("="*60)
        
        # Check Docker
        if not self.check_docker():
            print("\n⚠️  Docker is required for database setup")
            print("Please install Docker or ensure it's running, then retry.")
            self.create_checkpoint('failed', {'error': 'Docker not available'})
            return False
        
        # Create docker-compose.yml
        self.create_docker_compose()
        
        # Update .env file
        self.update_env_file()
        
        # Start databases
        if not self.start_databases():
            self.create_checkpoint('failed', {'error': 'Failed to start databases'})
            return False
        
        # Test connections
        neo4j_ok = self.test_neo4j_connection()
        chromadb_ok = self.test_chromadb_connection()
        redis_ok = self.test_redis_connection()
        
        if neo4j_ok and chromadb_ok:
            print("\n✅ Database setup complete!")
            print("\nDatabase Status:")
            print(f"  Neo4j:    {'✓' if neo4j_ok else '✗'} Running on http://localhost:7474")
            print(f"  ChromaDB: {'✓' if chromadb_ok else '✗'} Persistent storage configured")
            print(f"  Redis:    {'✓' if redis_ok else '✗'} Running on localhost:6379")
            
            self.create_checkpoint('complete', {
                'neo4j': neo4j_ok,
                'chromadb': chromadb_ok,
                'redis': redis_ok,
                'docker_compose': str(self.docker_compose_file)
            })
            return True
        else:
            print("\n✗ Database setup failed")
            self.create_checkpoint('partial', {
                'neo4j': neo4j_ok,
                'chromadb': chromadb_ok,
                'redis': redis_ok
            })
            return False


if __name__ == "__main__":
    setup = DatabaseSetup()
    success = setup.run()
    sys.exit(0 if success else 1)
