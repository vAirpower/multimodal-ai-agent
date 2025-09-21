"""
Document Ingestion Pipeline Package

This package provides document processing capabilities for various file formats,
including PDF, Word documents, PowerPoint presentations, and plain text files.
"""

from .document_parser import DocumentParser
from .ingestion_manager import DocumentIngestionManager

__version__ = "0.1.0"

__all__ = ['DocumentParser', 'DocumentIngestionManager']
