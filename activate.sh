#!/bin/bash
# Activate virtual environment for the project

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "✓ Virtual environment activated"
    echo "Python: $(which python)"
    echo "Pip: $(which pip)"
else
    echo "✗ Virtual environment not found. Run checkpoint_1_2_deps.py first."
fi
