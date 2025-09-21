"""
FastAPI Backend for Multimodal AI Agent
"""

from .app import app, lifespan
from .models import *
from .routes import *

__all__ = ['app', 'lifespan']
