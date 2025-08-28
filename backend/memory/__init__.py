"""
Memory Management Package

This package provides long-term memory capabilities using Mem0 AI,
with support for conversation history, knowledge persistence, and
relationship tracking across user sessions.
"""

from .mem0_manager import (
    Mem0MemoryManager,
    MemoryEntry,
    MemoryType,
    MemorySearchResult
)

__version__ = "0.1.0"

__all__ = [
    "Mem0MemoryManager",
    "MemoryEntry", 
    "MemoryType",
    "MemorySearchResult"
]
