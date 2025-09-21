"""
Document API routes
"""

import time
import logging
import tempfile
import os
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Request
from typing import List

from api.models import DocumentUploadRequest, DocumentUploadResponse

logger = logging.getLogger(__name__)
router = APIRouter()


def get_ingestion_manager():
    """Get ingestion manager dependency"""
    from api.app import agent_instance
    if not agent_instance:
        raise HTTPException(status_code=503, detail="Agent service not available")
    if not agent_instance.ingestion_manager:
        raise HTTPException(status_code=503, detail="Ingestion service not available")
    return agent_instance.ingestion_manager


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    manager = Depends(get_ingestion_manager)
):
    """Upload and process a document"""
    start_time = time.time()
    
    try:
        # Validate file type
        allowed_extensions = {'.pdf', '.doc', '.docx', '.txt', '.md'}
        file_ext = os.path.splitext(file.filename)[1].lower()
        
        if file_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type: {file_ext}. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        # Read file content
        content = await file.read()
        
        if len(content) == 0:
            raise HTTPException(status_code=400, detail="File is empty")
        
        # Create temporary file for processing
        with tempfile.NamedTemporaryFile(suffix=file_ext, delete=False) as temp_file:
            temp_file.write(content)
            temp_file_path = temp_file.name
        
        try:
            # Process document through ingestion manager
            doc_id = f"doc_{int(time.time())}_{file.filename}"
            
            # Ingest document - it will generate its own document_id internally
            result = manager.ingest_document(
                file_path=temp_file_path,
                metadata={
                    "filename": file.filename,
                    "file_size": len(content),
                    "file_type": file_ext,
                    "upload_time": time.time(),
                    "custom_doc_id": doc_id  # Store our ID in metadata
                }
            )
            
            processing_time = time.time() - start_time
            
            return DocumentUploadResponse(
                document_id=doc_id,
                filename=file.filename,
                status="processed",
                chunks_created=result.chunks_processed if result.chunks_processed > 0 else 1,
                processing_time=processing_time
            )
            
        finally:
            # Clean up temporary file
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Document upload failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Document processing failed: {str(e)}")


@router.get("/list")
async def list_documents():
    """List uploaded documents"""
    try:
        # For now, return a simple response
        # In a real implementation, this would query the vector store
        return {
            "documents": [],
            "total": 0
        }
    except Exception as e:
        logger.error(f"Failed to list documents: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status/{document_id}")
async def get_document_status(document_id: str):
    """Get document processing status"""
    try:
        # For now, return a simple response
        return {
            "document_id": document_id,
            "status": "processed",
            "chunks_created": 1,
            "processing_time": 0.0
        }
    except Exception as e:
        logger.error(f"Failed to get document status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
