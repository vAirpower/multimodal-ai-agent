"""
Mem0 Memory Manager

Integrates Mem0 AI for long-term memory persistence and retrieval.
Provides a unified interface for managing agent memories across sessions.
"""

import os
import json
import uuid
from pathlib import Path
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

# Mem0 imports
from mem0 import Memory

# Local imports
from database.neo4j_manager import Neo4jManager
from database.chromadb_manager import ChromaDBManager

# Logging
import logging

logger = logging.getLogger(__name__)


class MemoryType(Enum):
    """Types of memories."""
    CONVERSATION = "conversation"
    KNOWLEDGE = "knowledge"
    USER_PREFERENCE = "user_preference"
    TASK = "task"
    ENTITY = "entity"
    RELATIONSHIP = "relationship"
    CONTEXT = "context"
    SKILL = "skill"


@dataclass
class MemoryEntry:
    """Represents a single memory entry."""
    memory_id: str
    user_id: str
    agent_id: str
    content: str
    memory_type: MemoryType
    metadata: Dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    relevance_score: float = 1.0
    access_count: int = 0
    embedding: Optional[List[float]] = None
    related_memories: List[str] = field(default_factory=list)
    tags: List[str] = field(default_factory=list)


@dataclass
class MemorySearchResult:
    """Result from memory search."""
    memory: MemoryEntry
    score: float
    context: Optional[str] = None


class Mem0MemoryManager:
    """Manages long-term memory using Mem0 AI."""
    
    def __init__(self, 
                 config_path: Optional[str] = None,
                 user_id: Optional[str] = None,
                 agent_id: Optional[str] = None,
                 neo4j_manager: Optional[Neo4jManager] = None,
                 chromadb_manager: Optional[ChromaDBManager] = None):
        """
        Initialize the Mem0 memory manager.
        
        Args:
            config_path: Path to Mem0 configuration file
            user_id: Default user ID for memories
            agent_id: Default agent ID for memories
            neo4j_manager: Neo4j manager for graph storage
            chromadb_manager: ChromaDB manager for vector storage
        """
        self.user_id = user_id or str(uuid.uuid4())
        self.agent_id = agent_id or "multimodal-agent"
        
        # Initialize Mem0 configuration
        config = self._load_config(config_path)
        
        # Initialize Mem0 Memory - pass the dictionary directly
        self.memory = Memory.from_config(config_dict=config)
        
        # Initialize database managers
        self.neo4j = neo4j_manager
        self.chromadb = chromadb_manager
        
        # Local memory cache
        self.memory_cache = {}
        
        # Memory statistics
        self.stats = {
            "total_memories": 0,
            "memories_by_type": {},
            "last_access": None,
            "cache_hits": 0,
            "cache_misses": 0
        }
        
        logger.info(f"Initialized Mem0 Memory Manager for user: {self.user_id}")
    
    def _load_config(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """Load Mem0 configuration."""
        default_config = {
            "vector_store": {
                "provider": "chroma",
                "config": {
                    "collection_name": "mem0_memories",
                    "path": "./data/mem0"  # Changed from persist_directory to path
                    # Removed embedding_model as it's not allowed here
                }
            },
            "llm": {
                "provider": "openai",
                "config": {
                    "model": "gpt-4",
                    "temperature": 0.2
                }
            },
            "embedder": {
                "provider": "openai",
                "config": {
                    "model": "text-embedding-ada-002"  # Embedding model is configured here
                }
            },
            "history_db": {
                "type": "json",
                "config": {
                    "file_path": "./data/mem0/history.json"
                }
            },
            "version": "v1.1"
        }
        
        if config_path and Path(config_path).exists():
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                default_config.update(user_config)
        
        return default_config
    
    def add_memory(self,
                  content: str,
                  memory_type: MemoryType = MemoryType.CONVERSATION,
                  metadata: Optional[Dict[str, Any]] = None,
                  user_id: Optional[str] = None,
                  agent_id: Optional[str] = None,
                  tags: Optional[List[str]] = None) -> MemoryEntry:
        """
        Add a new memory.
        
        Args:
            content: The memory content
            memory_type: Type of memory
            metadata: Additional metadata
            user_id: User ID (uses default if not provided)
            agent_id: Agent ID (uses default if not provided)
            tags: Tags for categorization
            
        Returns:
            Created MemoryEntry
        """
        user_id = user_id or self.user_id
        agent_id = agent_id or self.agent_id
        
        # Create memory entry
        memory_entry = MemoryEntry(
            memory_id=str(uuid.uuid4()),
            user_id=user_id,
            agent_id=agent_id,
            content=content,
            memory_type=memory_type,
            metadata=metadata or {},
            tags=tags or []
        )
        
        # Add to Mem0
        mem0_metadata = {
            "memory_type": memory_type.value,
            "agent_id": agent_id,
            "tags": tags or [],
            "timestamp": memory_entry.created_at.isoformat()
        }
        if metadata:
            mem0_metadata.update(metadata)
        
        # Store in Mem0
        result = self.memory.add(
            messages=content,
            user_id=user_id,
            metadata=mem0_metadata
        )
        
        # Extract the memory ID from Mem0 response
        if result and 'results' in result and result['results']:
            memory_entry.memory_id = result['results'][0].get('id', memory_entry.memory_id)
        
        # Store in Neo4j if available (for graph relationships)
        if self.neo4j:
            self._store_in_neo4j(memory_entry)
        
        # Store in ChromaDB if available (for vector search)
        if self.chromadb:
            self._store_in_chromadb(memory_entry)
        
        # Update cache
        self.memory_cache[memory_entry.memory_id] = memory_entry
        
        # Update statistics
        self.stats["total_memories"] += 1
        if memory_type.value not in self.stats["memories_by_type"]:
            self.stats["memories_by_type"][memory_type.value] = 0
        self.stats["memories_by_type"][memory_type.value] += 1
        
        logger.info(f"Added memory: {memory_entry.memory_id} of type {memory_type.value}")
        
        return memory_entry
    
    def get_memory(self, memory_id: str) -> Optional[MemoryEntry]:
        """
        Retrieve a specific memory by ID.
        
        Args:
            memory_id: The memory ID
            
        Returns:
            MemoryEntry if found, None otherwise
        """
        # Check cache first
        if memory_id in self.memory_cache:
            self.stats["cache_hits"] += 1
            memory = self.memory_cache[memory_id]
            memory.access_count += 1
            return memory
        
        self.stats["cache_misses"] += 1
        
        # Query from Mem0
        memories = self.memory.get_all(user_id=self.user_id)
        
        for mem in memories:
            if mem.get('id') == memory_id:
                # Reconstruct MemoryEntry
                memory_entry = self._reconstruct_memory_entry(mem)
                
                # Update cache
                self.memory_cache[memory_id] = memory_entry
                
                return memory_entry
        
        return None
    
    def search_memories(self,
                       query: str,
                       memory_types: Optional[List[MemoryType]] = None,
                       user_id: Optional[str] = None,
                       limit: int = 10,
                       threshold: float = 0.5) -> List[MemorySearchResult]:
        """
        Search memories using semantic search.
        
        Args:
            query: Search query
            memory_types: Filter by memory types
            user_id: User ID (uses default if not provided)
            limit: Maximum number of results
            threshold: Minimum relevance score
            
        Returns:
            List of MemorySearchResult
        """
        user_id = user_id or self.user_id
        
        # Search using Mem0
        search_results = self.memory.search(
            query=query,
            user_id=user_id,
            limit=limit * 2  # Get more to filter
        )
        
        # Process and filter results
        results = []
        for result in search_results:
            memory_entry = self._reconstruct_memory_entry(result['memory'])
            
            # Filter by memory type if specified
            if memory_types and memory_entry.memory_type not in memory_types:
                continue
            
            # Filter by threshold
            score = result.get('score', 0.0)
            if score < threshold:
                continue
            
            search_result = MemorySearchResult(
                memory=memory_entry,
                score=score,
                context=result.get('context')
            )
            results.append(search_result)
            
            if len(results) >= limit:
                break
        
        # Sort by score
        results.sort(key=lambda x: x.score, reverse=True)
        
        return results
    
    def get_conversation_history(self,
                                 user_id: Optional[str] = None,
                                 limit: int = 50) -> List[MemoryEntry]:
        """
        Get conversation history for a user.
        
        Args:
            user_id: User ID (uses default if not provided)
            limit: Maximum number of memories to return
            
        Returns:
            List of conversation memories
        """
        return self.get_memories_by_type(
            memory_type=MemoryType.CONVERSATION,
            user_id=user_id,
            limit=limit
        )
    
    def get_memories_by_type(self,
                            memory_type: MemoryType,
                            user_id: Optional[str] = None,
                            limit: int = 50) -> List[MemoryEntry]:
        """
        Get memories of a specific type.
        
        Args:
            memory_type: Type of memory to retrieve
            user_id: User ID (uses default if not provided)
            limit: Maximum number of memories
            
        Returns:
            List of memories of the specified type
        """
        user_id = user_id or self.user_id
        
        # Get all memories
        all_memories = self.memory.get_all(user_id=user_id)
        
        # Filter by type
        filtered_memories = []
        for mem in all_memories:
            if mem.get('metadata', {}).get('memory_type') == memory_type.value:
                memory_entry = self._reconstruct_memory_entry(mem)
                filtered_memories.append(memory_entry)
                
                if len(filtered_memories) >= limit:
                    break
        
        return filtered_memories
    
    def update_memory(self,
                     memory_id: str,
                     content: Optional[str] = None,
                     metadata: Optional[Dict[str, Any]] = None,
                     tags: Optional[List[str]] = None) -> bool:
        """
        Update an existing memory.
        
        Args:
            memory_id: Memory ID to update
            content: New content (if provided)
            metadata: New metadata (if provided)
            tags: New tags (if provided)
            
        Returns:
            True if successful, False otherwise
        """
        # Get existing memory
        memory = self.get_memory(memory_id)
        if not memory:
            logger.warning(f"Memory not found: {memory_id}")
            return False
        
        # Update fields
        if content:
            memory.content = content
        if metadata:
            memory.metadata.update(metadata)
        if tags:
            memory.tags = tags
        memory.updated_at = datetime.now()
        
        # Update in Mem0
        self.memory.update(
            memory_id=memory_id,
            data=content if content else memory.content,
            metadata=memory.metadata
        )
        
        # Update cache
        self.memory_cache[memory_id] = memory
        
        # Update in databases if available
        if self.neo4j:
            self._update_in_neo4j(memory)
        if self.chromadb:
            self._update_in_chromadb(memory)
        
        logger.info(f"Updated memory: {memory_id}")
        return True
    
    def delete_memory(self, memory_id: str) -> bool:
        """
        Delete a memory.
        
        Args:
            memory_id: Memory ID to delete
            
        Returns:
            True if successful, False otherwise
        """
        # Delete from Mem0
        self.memory.delete(memory_id=memory_id)
        
        # Delete from cache
        if memory_id in self.memory_cache:
            memory = self.memory_cache[memory_id]
            del self.memory_cache[memory_id]
            
            # Update statistics
            self.stats["total_memories"] -= 1
            if memory.memory_type.value in self.stats["memories_by_type"]:
                self.stats["memories_by_type"][memory.memory_type.value] -= 1
        
        # Delete from databases if available
        if self.neo4j:
            self._delete_from_neo4j(memory_id)
        if self.chromadb:
            self._delete_from_chromadb(memory_id)
        
        logger.info(f"Deleted memory: {memory_id}")
        return True
    
    def create_memory_relationship(self,
                                  memory_id1: str,
                                  memory_id2: str,
                                  relationship_type: str) -> bool:
        """
        Create a relationship between two memories.
        
        Args:
            memory_id1: First memory ID
            memory_id2: Second memory ID
            relationship_type: Type of relationship
            
        Returns:
            True if successful
        """
        # Get both memories
        memory1 = self.get_memory(memory_id1)
        memory2 = self.get_memory(memory_id2)
        
        if not memory1 or not memory2:
            logger.warning(f"One or both memories not found: {memory_id1}, {memory_id2}")
            return False
        
        # Add to related memories
        if memory_id2 not in memory1.related_memories:
            memory1.related_memories.append(memory_id2)
        if memory_id1 not in memory2.related_memories:
            memory2.related_memories.append(memory_id1)
        
        # Create relationship in Neo4j if available
        if self.neo4j:
            self.neo4j.create_relationship(
                from_id=memory_id1,
                to_id=memory_id2,
                relationship_type=relationship_type,
                properties={
                    "created_at": datetime.now().isoformat(),
                    "bidirectional": True
                }
            )
        
        logger.info(f"Created relationship: {memory_id1} -{relationship_type}-> {memory_id2}")
        return True
    
    def get_related_memories(self,
                            memory_id: str,
                            max_depth: int = 2) -> List[MemoryEntry]:
        """
        Get memories related to a specific memory.
        
        Args:
            memory_id: Memory ID
            max_depth: Maximum depth of relationships to traverse
            
        Returns:
            List of related memories
        """
        related = []
        visited = set()
        
        def traverse(mem_id: str, depth: int):
            if depth > max_depth or mem_id in visited:
                return
            
            visited.add(mem_id)
            memory = self.get_memory(mem_id)
            
            if memory:
                related.append(memory)
                
                # Traverse related memories
                for related_id in memory.related_memories:
                    traverse(related_id, depth + 1)
        
        # Start traversal from the given memory
        traverse(memory_id, 0)
        
        # Remove the original memory from results
        related = [m for m in related if m.memory_id != memory_id]
        
        return related
    
    def _reconstruct_memory_entry(self, mem0_memory: Dict[str, Any]) -> MemoryEntry:
        """Reconstruct a MemoryEntry from Mem0 memory data."""
        metadata = mem0_memory.get('metadata', {})
        
        memory_entry = MemoryEntry(
            memory_id=mem0_memory.get('id', str(uuid.uuid4())),
            user_id=mem0_memory.get('user_id', self.user_id),
            agent_id=metadata.get('agent_id', self.agent_id),
            content=mem0_memory.get('memory', ''),
            memory_type=MemoryType(metadata.get('memory_type', MemoryType.CONVERSATION.value)),
            metadata=metadata,
            tags=metadata.get('tags', []),
            created_at=datetime.fromisoformat(metadata.get('timestamp', datetime.now().isoformat()))
        )
        
        return memory_entry
    
    def _store_in_neo4j(self, memory: MemoryEntry):
        """Store memory in Neo4j graph database."""
        if not self.neo4j:
            return
        
        try:
            # Create node for memory
            self.neo4j.create_entity(
                entity_id=memory.memory_id,
                entity_type="Memory",
                properties={
                    "user_id": memory.user_id,
                    "agent_id": memory.agent_id,
                    "memory_type": memory.memory_type.value,
                    "content": memory.content[:500],  # Store truncated content
                    "created_at": memory.created_at.isoformat(),
                    "tags": json.dumps(memory.tags)
                }
            )
        except Exception as e:
            logger.error(f"Failed to store memory in Neo4j: {e}")
    
    def _store_in_chromadb(self, memory: MemoryEntry):
        """Store memory in ChromaDB for vector search."""
        if not self.chromadb:
            return
        
        try:
            # Store in ChromaDB
            self.chromadb.add_documents(
                documents=[memory.content],
                metadatas=[{
                    "memory_id": memory.memory_id,
                    "user_id": memory.user_id,
                    "agent_id": memory.agent_id,
                    "memory_type": memory.memory_type.value,
                    "created_at": memory.created_at.isoformat()
                }],
                ids=[memory.memory_id]
            )
        except Exception as e:
            logger.error(f"Failed to store memory in ChromaDB: {e}")
    
    def _update_in_neo4j(self, memory: MemoryEntry):
        """Update memory in Neo4j."""
        if not self.neo4j:
            return
        
        try:
            self.neo4j.update_entity(
                entity_id=memory.memory_id,
                properties={
                    "content": memory.content[:500],
                    "updated_at": memory.updated_at.isoformat(),
                    "tags": json.dumps(memory.tags)
                }
            )
        except Exception as e:
            logger.error(f"Failed to update memory in Neo4j: {e}")
    
    def _update_in_chromadb(self, memory: MemoryEntry):
        """Update memory in ChromaDB."""
        if not self.chromadb:
            return
        
        try:
            self.chromadb.update_document(
                document_id=memory.memory_id,
                document=memory.content,
                metadata={
                    "memory_id": memory.memory_id,
                    "user_id": memory.user_id,
                    "agent_id": memory.agent_id,
                    "memory_type": memory.memory_type.value,
                    "updated_at": memory.updated_at.isoformat()
                }
            )
        except Exception as e:
            logger.error(f"Failed to update memory in ChromaDB: {e}")
    
    def _delete_from_neo4j(self, memory_id: str):
        """Delete memory from Neo4j."""
        if not self.neo4j:
            return
        
        try:
            self.neo4j.delete_entity(memory_id)
        except Exception as e:
            logger.error(f"Failed to delete memory from Neo4j: {e}")
    
    def _delete_from_chromadb(self, memory_id: str):
        """Delete memory from ChromaDB."""
        if not self.chromadb:
            return
        
        try:
            self.chromadb.delete_document(memory_id)
        except Exception as e:
            logger.error(f"Failed to delete memory from ChromaDB: {e}")
    
    def export_memories(self, output_path: Union[str, Path], user_id: Optional[str] = None):
        """
        Export all memories to a JSON file.
        
        Args:
            output_path: Path to save the export
            user_id: User ID (uses default if not provided)
        """
        user_id = user_id or self.user_id
        output_path = Path(output_path)
        
        # Get all memories
        memories = self.memory.get_all(user_id=user_id)
        
        # Prepare export data
        export_data = {
            "export_date": datetime.now().isoformat(),
            "user_id": user_id,
            "agent_id": self.agent_id,
            "total_memories": len(memories),
            "memories": memories,
            "statistics": self.stats
        }
        
        # Save to file
        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2, default=str)
        
        logger.info(f"Exported {len(memories)} memories to {output_path}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get memory statistics."""
        self.stats["last_access"] = datetime.now().isoformat()
        return self.stats.copy()
