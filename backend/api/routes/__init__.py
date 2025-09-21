"""
API Routes for Multimodal AI Agent
"""

from .agent import router as agent_router
from .chat import router as chat_router
from .document import router as document_router
from .memory import router as memory_router
from .tool import router as tool_router
from .auth import router as auth_router
from .websocket import router as websocket_router

__all__ = [
    'agent_router',
    'chat_router',
    'document_router',
    'memory_router',
    'tool_router',
    'auth_router',
    'websocket_router'
]
