# Recovery Guide

## System Recovery Procedures

### 1. Context Reset Recovery

When the AI coding session is restarted:

```bash
# Step 1: Check current state
cat PROJECT_STATE.yaml
cat .checkpoints/last_checkpoint.json

# Step 2: Validate system
python scripts/health_check.py

# Step 3: Resume from checkpoint
python scripts/resume_from_checkpoint.py --auto-detect
```

### 2. Checkpoint Recovery

To recover from a specific checkpoint:

```bash
python scripts/recover_from_checkpoint.py --checkpoint 2.1
```

### 3. Database Recovery

If databases are corrupted:

```bash
# Neo4j recovery
python scripts/recover_neo4j.py

# ChromaDB recovery
python scripts/recover_chroma.py
```

### 4. Dependency Recovery

If dependencies are broken:

```bash
# Clean install
rm -rf venv
python -m venv venv
source venv/bin/activate
pip install -r requirements-base.txt
```

### 5. Complete Reset

For full system reset:

```bash
python scripts/full_reset.py --preserve-data
```

## Checkpoint Status

| Checkpoint | Description | Status | Recovery Command |
|------------|-------------|--------|------------------|
| 1.1 | Project Structure | ✓ | `python scripts/checkpoint_1_1_init.py` |
| 1.2 | Dependencies | - | `python scripts/checkpoint_1_2_deps.py` |
| 1.3 | Databases | - | `python scripts/checkpoint_1_3_db.py` |
| 2.1 | LLM Providers | - | `python scripts/checkpoint_2_1_llm.py` |

## Emergency Contacts

- Lead Engineer: Check PROJECT_STATE.yaml
- Last Known Good State: Git tag `last-stable`
