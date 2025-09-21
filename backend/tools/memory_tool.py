"""
Memory Tool Implementation

Provides memory operations using Mem0.
"""

import logging
from typing import Dict, Any, Optional

from .base_tool import BaseTool, ToolConfig, ToolResult, ToolStatus


logger = logging.getLogger(__name__)


class MemoryTool(BaseTool):
    """Tool for memory operations using Mem0."""
    
    def __init__(
        self,
        config: Optional[ToolConfig] = None,
        memory_manager=None
    ):
        """
        Initialize the memory tool.
        
        Args:
            config: Tool configuration
            memory_manager: Mem0 memory manager instance
        """
        super().__init__(config)
        self.memory_manager = memory_manager
        
    def _get_default_config(self) -> ToolConfig:
        """Get default configuration."""
        return ToolConfig(
            name="memory",
            description="Store, retrieve, and manage long-term memory",
            parameters_schema={
                "type": "object",
                "properties": {
                    "operation": {
                        "type": "string",
                        "enum": ["store", "retrieve", "search", "update", "delete"],
                        "description": "Memory operation to perform"
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to store or search for"
                    },
                    "user_id": {
                        "type": "string",
                        "description": "User ID for memory isolation",
                        "default": "default"
                    },
                    "memory_id": {
                        "type": "string",
                        "description": "Specific memory ID for update/delete"
                    },
                    "metadata": {
                        "type": "object",
                        "description": "Additional metadata for the memory"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of memories to retrieve",
                        "default": 5
                    }
                },
                "required": ["operation"]
            }
        )
        
    async def _execute_impl(self, **kwargs) -> ToolResult:
        """
        Execute memory operation.
        
        Args:
            **kwargs: Memory operation parameters
            
        Returns:
            Operation result
        """
        if not self.memory_manager:
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error="Memory manager not available"
            )
            
        operation = kwargs.get("operation")
        content = kwargs.get("content", "")
        user_id = kwargs.get("user_id", "default")
        memory_id = kwargs.get("memory_id")
        metadata = kwargs.get("metadata", {})
        limit = kwargs.get("limit", 5)
        
        try:
            if operation == "store":
                # Store new memory
                result = await self.memory_manager.add_memory(
                    content=content,
                    user_id=user_id,
                    metadata=metadata
                )
                
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={
                        "operation": "store",
                        "success": True,
                        "memory_id": result.get("id") if isinstance(result, dict) else None,
                        "message": "Memory stored successfully"
                    }
                )
                
            elif operation == "retrieve":
                # Retrieve memories for user
                memories = await self.memory_manager.get_memories(
                    user_id=user_id,
                    limit=limit
                )
                
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={
                        "operation": "retrieve",
                        "memories": memories,
                        "count": len(memories) if memories else 0
                    }
                )
                
            elif operation == "search":
                # Search memories
                search_results = await self.memory_manager.search_memories(
                    query=content,
                    user_id=user_id,
                    limit=limit
                )
                
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={
                        "operation": "search",
                        "query": content,
                        "results": search_results,
                        "count": len(search_results) if search_results else 0
                    }
                )
                
            elif operation == "update":
                # Update existing memory
                if not memory_id:
                    return ToolResult(
                        status=ToolStatus.INVALID_INPUT,
                        data=None,
                        error="memory_id required for update operation"
                    )
                    
                success = await self.memory_manager.update_memory(
                    memory_id=memory_id,
                    content=content,
                    metadata=metadata
                )
                
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={
                        "operation": "update",
                        "success": success,
                        "memory_id": memory_id,
                        "message": "Memory updated" if success else "Update failed"
                    }
                )
                
            elif operation == "delete":
                # Delete memory
                if not memory_id:
                    return ToolResult(
                        status=ToolStatus.INVALID_INPUT,
                        data=None,
                        error="memory_id required for delete operation"
                    )
                    
                success = await self.memory_manager.delete_memory(
                    memory_id=memory_id,
                    user_id=user_id
                )
                
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={
                        "operation": "delete",
                        "success": success,
                        "memory_id": memory_id,
                        "message": "Memory deleted" if success else "Delete failed"
                    }
                )
                
            else:
                return ToolResult(
                    status=ToolStatus.INVALID_INPUT,
                    data=None,
                    error=f"Unknown operation: {operation}"
                )
                
        except Exception as e:
            logger.error(f"Memory operation failed: {str(e)}")
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error=str(e)
            )
