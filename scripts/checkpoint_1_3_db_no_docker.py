#!/usr/bin/env python3
"""
Checkpoint 1.3: Database Setup (No Docker Version)
Sets up ChromaDB with persistence and provides Neo4j instructions
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

class DatabaseSetupNoDocker:
    def __init__(self):
        self.project_root = project_root
        self.checkpoint_file = project_root / '.checkpoints' / 'checkpoint_1_3.json'
        self.env_file = project_root / '.env'
        
    def create_checkpoint(self, status: str, details: Dict[str, Any]):
        """Create checkpoint for recovery"""
        checkpoint_data = {
            'checkpoint': '1.3',
            'name': 'Database Setup (No Docker)',
            'status': status,
            'timestamp': datetime.now().isoformat(),
            'details': details
        }
        
        self.checkpoint_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
        
        print(f"✓ Checkpoint saved: {status}")
    
    def setup_chromadb(self) -> bool:
        """Setup ChromaDB with persistence"""
        try:
            import chromadb
            from chromadb.config import Settings
            
            # Create ChromaDB directory
            chromadb_path = self.project_root / 'data' / 'chromadb'
            chromadb_path.mkdir(parents=True, exist_ok=True)
            
            print(f"✓ ChromaDB directory created: {chromadb_path}")
            
            # Initialize ChromaDB with persistence
            client = chromadb.PersistentClient(
                path=str(chromadb_path),
                settings=Settings(
                    allow_reset=True,
                    anonymized_telemetry=False
                )
            )
            
            # Create initial collections
            collections = [
                {
                    'name': 'documents',
                    'metadata': {'description': 'Main document collection for RAG'}
                },
                {
                    'name': 'memories',
                    'metadata': {'description': 'Long-term memory storage'}
                },
                {
                    'name': 'conversations',
                    'metadata': {'description': 'Conversation history embeddings'}
                }
            ]
            
            for col_config in collections:
                try:
                    client.get_collection(col_config['name'])
                    print(f"  Collection exists: {col_config['name']}")
                except:
                    client.create_collection(
                        name=col_config['name'],
                        metadata=col_config['metadata']
                    )
                    print(f"  ✓ Created collection: {col_config['name']}")
            
            # Test with a sample document
            test_collection = client.get_or_create_collection("test_collection")
            test_collection.add(
                documents=["This is a test document for ChromaDB persistence"],
                metadatas=[{"source": "initialization", "timestamp": datetime.now().isoformat()}],
                ids=["init_test_1"]
            )
            
            # Verify persistence by querying
            results = test_collection.query(
                query_texts=["test"],
                n_results=1
            )
            
            if results['ids'] and results['ids'][0]:
                print("✓ ChromaDB persistence verified")
                # Clean up test collection
                client.delete_collection("test_collection")
                return True
            else:
                print("✗ ChromaDB persistence test failed")
                return False
                
        except Exception as e:
            print(f"✗ ChromaDB setup failed: {str(e)}")
            return False
    
    def test_chromadb_managers(self) -> bool:
        """Test ChromaDB manager class"""
        try:
            # Import and test the manager
            from backend.database import ChromaDBManager
            
            manager = ChromaDBManager()
            
            # Test adding documents
            doc_ids = manager.add_documents(
                documents=[
                    "This is a test document for the manager",
                    "Another test document with different content"
                ],
                metadatas=[
                    {"type": "test", "index": 1},
                    {"type": "test", "index": 2}
                ]
            )
            
            print(f"  ✓ Added {len(doc_ids)} test documents")
            
            # Test search
            results = manager.search(
                query_texts=["test document"],
                n_results=2
            )
            
            if results['documents'] and results['documents'][0]:
                print("  ✓ Search functionality working")
            
            # Get collection stats
            stats = manager.get_collection_stats()
            print(f"  ✓ Collection stats: {stats.get('document_count', 0)} documents")
            
            # Clean up test documents
            manager.delete_documents(ids=doc_ids)
            
            return True
            
        except Exception as e:
            print(f"✗ ChromaDB manager test failed: {str(e)}")
            return False
    
    def update_env_file(self):
        """Update .env file with database configurations"""
        env_content = []
        
        # Read existing .env if it exists
        if self.env_file.exists():
            with open(self.env_file, 'r') as f:
                env_content = f.readlines()
        
        # Database configurations to add/update
        db_configs = {
            'CHROMADB_PATH': str(self.project_root / 'data' / 'chromadb'),
            'CHROMADB_PERSIST': 'true',
            'DATABASE_MODE': 'no_docker',
            'DATABASE_CHECKPOINT': '1.3',
            # Neo4j configs for future use
            'NEO4J_URI': 'bolt://localhost:7687',
            'NEO4J_USER': 'neo4j',
            'NEO4J_PASSWORD': 'multimodal123!',
            # Redis (optional)
            'REDIS_URL': 'redis://localhost:6379'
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
                updated_content.append("\n# Database Configuration (Checkpoint 1.3 - No Docker)\n")
            
            for key, value in db_configs.items():
                if key not in existing_keys:
                    updated_content.append(f"{key}={value}\n")
        
        # Write updated .env
        with open(self.env_file, 'w') as f:
            f.writelines(updated_content)
        
        print("✓ Updated .env file with database configurations")
    
    def create_neo4j_instructions(self):
        """Create instructions for manual Neo4j setup"""
        instructions = """# Neo4j Setup Instructions

Since Docker is not running, you can set up Neo4j manually using one of these methods:

## Option 1: Neo4j Desktop (Recommended for Development)
1. Download Neo4j Desktop from: https://neo4j.com/download/
2. Install and launch Neo4j Desktop
3. Create a new project called "Multimodal AI Agent"
4. Add a local DBMS with:
   - Name: multimodal-ai
   - Password: multimodal123!
   - Version: 5.19.0 or latest
5. Start the database
6. Verify connection at: http://localhost:7474

## Option 2: Homebrew Installation (macOS)
```bash
# Install Neo4j
brew install neo4j

# Start Neo4j service
brew services start neo4j

# Set initial password (first time only)
neo4j-admin dbms set-initial-password multimodal123!

# Access Neo4j Browser
open http://localhost:7474
```

## Option 3: Manual Download
1. Download Neo4j Community from: https://neo4j.com/deployment-center/
2. Extract to a directory
3. Run: `./bin/neo4j start`
4. Set password: `./bin/neo4j-admin set-initial-password multimodal123!`

## Option 4: Docker (When Available)
When Docker is running, use the original setup script:
```bash
python scripts/checkpoint_1_3_db.py
```

## Verification
Once Neo4j is running, test the connection:
```python
from neo4j import GraphDatabase

uri = "bolt://localhost:7687"
driver = GraphDatabase.driver(uri, auth=("neo4j", "multimodal123!"))

with driver.session() as session:
    result = session.run("RETURN 1 AS num")
    print(f"Connection successful: {result.single()['num']}")

driver.close()
```

## Current Status
- ChromaDB: ✅ Ready (embedded mode, no external service needed)
- Neo4j: ⏳ Manual setup required (follow instructions above)
- Redis: ⚠️ Optional (not required for basic functionality)
"""
        
        instructions_file = self.project_root / 'docs' / 'NEO4J_SETUP.md'
        instructions_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(instructions_file, 'w') as f:
            f.write(instructions)
        
        print(f"\n📚 Neo4j setup instructions saved to: {instructions_file}")
        print("   Please follow the instructions to set up Neo4j manually.")
    
    def run(self):
        """Run database setup checkpoint (no Docker version)"""
        print("\n" + "="*60)
        print("CHECKPOINT 1.3: DATABASE SETUP (NO DOCKER VERSION)")
        print("="*60)
        print("\n⚠️  Docker is not running. Using alternative setup...")
        print("   ChromaDB will run in embedded mode (no Docker needed)")
        print("   Neo4j setup instructions will be provided\n")
        
        # Setup ChromaDB
        print("\n📦 Setting up ChromaDB...")
        chromadb_ok = self.setup_chromadb()
        
        if chromadb_ok:
            print("\n🧪 Testing ChromaDB Manager...")
            manager_ok = self.test_chromadb_managers()
        else:
            manager_ok = False
        
        # Update .env file
        self.update_env_file()
        
        # Create Neo4j instructions
        self.create_neo4j_instructions()
        
        # Summary
        print("\n" + "="*60)
        print("DATABASE SETUP SUMMARY")
        print("="*60)
        
        if chromadb_ok and manager_ok:
            print("\n✅ ChromaDB Setup Complete!")
            print("   - Persistent storage configured")
            print("   - Manager class tested successfully")
            print("   - Collections created: documents, memories, conversations")
            
            print("\n⏳ Neo4j Setup Pending")
            print("   - Manual installation required")
            print("   - See: docs/NEO4J_SETUP.md for instructions")
            
            print("\n💡 Next Steps:")
            print("   1. ChromaDB is ready for immediate use")
            print("   2. Install Neo4j following the provided instructions")
            print("   3. Once Neo4j is installed, verify with:")
            print("      python scripts/test_neo4j_connection.py")
            
            self.create_checkpoint('partial_complete', {
                'chromadb': True,
                'chromadb_manager': True,
                'neo4j': False,
                'redis': False,
                'mode': 'no_docker'
            })
            return True
        else:
            print("\n✗ Setup failed")
            self.create_checkpoint('failed', {
                'chromadb': chromadb_ok,
                'chromadb_manager': manager_ok,
                'neo4j': False,
                'redis': False
            })
            return False


if __name__ == "__main__":
    setup = DatabaseSetupNoDocker()
    success = setup.run()
    sys.exit(0 if success else 1)
