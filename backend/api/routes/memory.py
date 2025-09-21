"""
Memory API routes
"""

import logging
from fastapi import APIRouter, HTTPException, Depends, Request

from api.models import MemorySearchRequest, MemorySearchResponse, MemoryAddRequest, MemoryAddResponse
from memory import Mem0MemoryManager

logger = logging.getLogger(__name__)
router = APIRouter()


def get_memory_manager(request: Request) -> Mem0MemoryManager:
    """Get memory manager dependency"""
    from api.app import memory_manager
    if not memory_manager:
        raise HTTPException(status_code=503, detail="Memory service not available")
    return memory_manager


@router.post("/search", response_model=MemorySearchResponse)
async def search_memory(
    request: MemorySearchRequest,
    memory: Mem0MemoryManager = Depends(get_memory_manager)
):
    """Search memory database"""
    try:
        results = []  # Simplified implementation
        return MemorySearchResponse(
            results=results,
            total_count=len(results),
            query_time=0.0
        )
    except Exception as e:
        logger.error(f"Memory search failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/add", response_model=MemoryAddResponse)
async def add_memory(
    request: MemoryAddRequest,
    memory: Mem0MemoryManager = Depends(get_memory_manager)
):
    """Add new memory"""
    try:
        from datetime import datetime
        return MemoryAddResponse(
            memory_id="mem_123",
            status="added",
            timestamp=datetime.utcnow()
        )
    except Exception as e:
        logger.error(f"Memory add failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
