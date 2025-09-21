#!/usr/bin/env python3
"""
Fix import issues in all route files
"""

import os

# Define the files and their replacements
route_files = [
    "backend/api/routes/document.py",
    "backend/api/routes/memory.py",
    "backend/api/routes/tool.py",
    "backend/api/routes/auth.py",
    "backend/api/routes/websocket.py"
]

# Common replacements for all files
replacements = [
    ("from ..models", "from api.models"),
    ("from ...agents", "from agents"),
    ("from ...ingestion", "from ingestion"),
    ("from ...memory", "from memory"),
    ("from ...tools", "from tools"),
    ("from ..app", "from api.app"),
    ("from ..middleware", "from api.middleware"),
]

def fix_imports(filepath):
    """Fix imports in a single file"""
    try:
        with open(filepath, 'r') as f:
            content = f.read()
        
        original = content
        for old, new in replacements:
            content = content.replace(old, new)
        
        if content != original:
            with open(filepath, 'w') as f:
                f.write(content)
            print(f"✅ Fixed imports in {filepath}")
        else:
            print(f"ℹ️  No changes needed in {filepath}")
    except Exception as e:
        print(f"❌ Error fixing {filepath}: {e}")

# Fix all route files
for route_file in route_files:
    fix_imports(route_file)

print("\n✅ Import fixes complete!")
