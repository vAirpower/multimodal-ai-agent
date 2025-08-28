# Neo4j Setup Instructions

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
