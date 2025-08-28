# Multimodal AI Agent with Long-Term Memory

## Overview
A sophisticated AI assistant that combines multimodal understanding, persistent memory, and advanced reasoning capabilities.

## Features
- 🧠 Long-term memory via Mem0 framework
- 🎯 Multimodal processing (text, images, documents)
- 🔄 Graph RAG for complex relationships
- 🔧 Flexible LLM provider system
- 📊 Knowledge graph integration
- 🚀 Production-ready with checkpointing

## Quick Start

1. **Setup Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements-base.txt
   ```

2. **Configure Services**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys
   ```

3. **Initialize Project**
   ```bash
   python scripts/checkpoint_1_1_init.py
   python scripts/checkpoint_1_2_deps.py
   ```

4. **Run Health Check**
   ```bash
   python scripts/health_check.py
   ```

## Recovery

If you need to resume work after a context reset:
```bash
python scripts/resume_from_checkpoint.py --auto-detect
```

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [API Documentation](docs/api/)
- [Deployment Guide](docs/deployment/)
- [Recovery Guide](.recovery/RECOVERY_GUIDE.md)

## Checkpoints

Current checkpoint: 1.1 - Project Structure Initialized
Next checkpoint: 1.2 - Dependencies Installation

## License

Private - All Rights Reserved
