"""
ChromaDB Manager
Handles vector database operations for semantic search and retrieval
"""

import os
import logging
import hashlib
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from pathlib import Path
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import numpy as np

logger = logging.getLogger(__name__)


class ChromaDBManager:
    """Manager for ChromaDB vector database operations"""
    
    def __init__(self, persist_path: str = None, collection_name: str = "default"):
        """
        Initialize ChromaDB client with persistence
        
        Args:
            persist_path: Path for persistent storage (defaults to env variable CHROMADB_PATH)
            collection_name: Name of the collection to use
        """
        self.persist_path = persist_path or os.getenv(
            'CHROMADB_PATH', 
            str(Path.home() / 'AI_Projects' / 'multimodal-ai-agent' / 'data' / 'chromadb')
        )
        
        # Ensure directory exists
        Path(self.persist_path).mkdir(parents=True, exist_ok=True)
        
        # Initialize client with persistence
        self.client = chromadb.PersistentClient(
            path=self.persist_path,
            settings=Settings(
                allow_reset=True,
                anonymized_telemetry=False
            )
        )
        
        # Initialize embedding function (using default sentence-transformers)
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"  # Lightweight, good for general use
        )
        
        # Get or create collection
        self.collection_name = collection_name
        self.collection = self.get_or_create_collection(collection_name)
        
        logger.info(f"ChromaDB initialized with persistence at {self.persist_path}")
    
    def get_or_create_collection(self, name: str, metadata: Dict[str, Any] = None) -> chromadb.Collection:
        """
        Get an existing collection or create a new one
        
        Args:
            name: Collection name
            metadata: Collection metadata
        
        Returns:
            ChromaDB collection object
        """
        metadata = metadata or {"description": f"Collection: {name}"}
        
        try:
            collection = self.client.get_collection(
                name=name,
                embedding_function=self.embedding_function
            )
            logger.info(f"Loaded existing collection: {name}")
        except Exception:
            collection = self.client.create_collection(
                name=name,
                embedding_function=self.embedding_function,
                metadata=metadata
            )
            logger.info(f"Created new collection: {name}")
        
        return collection
    
    def list_collections(self) -> List[str]:
        """
        List all available collections
        
        Returns:
            List of collection names
        """
        collections = self.client.list_collections()
        return [col.name for col in collections]
    
    def delete_collection(self, name: str) -> bool:
        """
        Delete a collection
        
        Args:
            name: Collection name to delete
        
        Returns:
            True if deleted successfully
        """
        try:
            self.client.delete_collection(name)
            logger.info(f"Deleted collection: {name}")
            
            # Reset current collection if it was deleted
            if name == self.collection_name:
                self.collection = self.get_or_create_collection("default")
                self.collection_name = "default"
            
            return True
        except Exception as e:
            logger.error(f"Failed to delete collection {name}: {str(e)}")
            return False
    
    def switch_collection(self, name: str) -> chromadb.Collection:
        """
        Switch to a different collection
        
        Args:
            name: Collection name to switch to
        
        Returns:
            New active collection
        """
        self.collection = self.get_or_create_collection(name)
        self.collection_name = name
        logger.info(f"Switched to collection: {name}")
        return self.collection
    
    # Document Operations
    
    def add_documents(self, documents: List[str], metadatas: List[Dict[str, Any]] = None,
                     ids: List[str] = None) -> List[str]:
        """
        Add documents to the collection
        
        Args:
            documents: List of document texts
            metadatas: List of metadata dictionaries for each document
            ids: List of unique IDs (will be generated if not provided)
        
        Returns:
            List of document IDs
        """
        if not documents:
            return []
        
        # Generate IDs if not provided
        if ids is None:
            ids = [self._generate_id(doc) for doc in documents]
        
        # Ensure metadatas list matches documents
        if metadatas is None:
            metadatas = [{"timestamp": datetime.now().isoformat()} for _ in documents]
        elif len(metadatas) < len(documents):
            # Pad with empty dicts
            metadatas.extend([{"timestamp": datetime.now().isoformat()} 
                            for _ in range(len(documents) - len(metadatas))])
        
        # Add timestamp to all metadata
        for metadata in metadatas:
            if "timestamp" not in metadata:
                metadata["timestamp"] = datetime.now().isoformat()
        
        # Add to collection
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Added {len(documents)} documents to collection {self.collection_name}")
        return ids
    
    def update_documents(self, documents: List[str], metadatas: List[Dict[str, Any]] = None,
                        ids: List[str] = None) -> bool:
        """
        Update existing documents in the collection
        
        Args:
            documents: List of updated document texts
            metadatas: List of updated metadata dictionaries
            ids: List of document IDs to update
        
        Returns:
            True if update successful
        """
        if not ids:
            logger.error("IDs required for update operation")
            return False
        
        try:
            # Update timestamp in metadata
            if metadatas:
                for metadata in metadatas:
                    metadata["updated_at"] = datetime.now().isoformat()
            
            self.collection.update(
                documents=documents if documents else None,
                metadatas=metadatas if metadatas else None,
                ids=ids
            )
            
            logger.info(f"Updated {len(ids)} documents in collection {self.collection_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to update documents: {str(e)}")
            return False
    
    def delete_documents(self, ids: List[str] = None, where: Dict[str, Any] = None) -> bool:
        """
        Delete documents from the collection
        
        Args:
            ids: List of document IDs to delete
            where: Metadata filter for deletion
        
        Returns:
            True if deletion successful
        """
        try:
            if ids:
                self.collection.delete(ids=ids)
                logger.info(f"Deleted {len(ids)} documents from collection {self.collection_name}")
            elif where:
                self.collection.delete(where=where)
                logger.info(f"Deleted documents matching filter from collection {self.collection_name}")
            else:
                logger.warning("No deletion criteria provided")
                return False
            
            return True
        except Exception as e:
            logger.error(f"Failed to delete documents: {str(e)}")
            return False
    
    def get_documents(self, ids: List[str] = None, where: Dict[str, Any] = None,
                     limit: int = 10) -> Dict[str, Any]:
        """
        Get documents by IDs or metadata filter
        
        Args:
            ids: List of document IDs to retrieve
            where: Metadata filter
            limit: Maximum number of documents to return
        
        Returns:
            Dictionary with documents, metadatas, and ids
        """
        try:
            result = self.collection.get(
                ids=ids,
                where=where,
                limit=limit
            )
            return result
        except Exception as e:
            logger.error(f"Failed to get documents: {str(e)}")
            return {"ids": [], "documents": [], "metadatas": []}
    
    # Search Operations
    
    def search(self, query_texts: List[str], n_results: int = 10,
              where: Dict[str, Any] = None, include: List[str] = None) -> Dict[str, Any]:
        """
        Search for similar documents using semantic search
        
        Args:
            query_texts: List of query texts
            n_results: Number of results per query
            where: Metadata filter
            include: What to include in results (documents, metadatas, distances, embeddings)
        
        Returns:
            Search results with documents, metadatas, distances
        """
        include = include or ["documents", "metadatas", "distances"]
        
        try:
            results = self.collection.query(
                query_texts=query_texts,
                n_results=n_results,
                where=where,
                include=include
            )
            
            # Log search metrics
            if results.get("distances"):
                avg_distance = np.mean([d for sublist in results["distances"] for d in sublist])
                logger.info(f"Search completed. Average distance: {avg_distance:.4f}")
            
            return results
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    def search_with_embeddings(self, embeddings: List[List[float]], n_results: int = 10,
                              where: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Search using pre-computed embeddings
        
        Args:
            embeddings: List of embedding vectors
            n_results: Number of results per query
            where: Metadata filter
        
        Returns:
            Search results
        """
        try:
            results = self.collection.query(
                query_embeddings=embeddings,
                n_results=n_results,
                where=where,
                include=["documents", "metadatas", "distances"]
            )
            return results
        except Exception as e:
            logger.error(f"Embedding search failed: {str(e)}")
            return {"ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]]}
    
    # Utility Methods
    
    def _generate_id(self, content: str) -> str:
        """
        Generate a unique ID for a document
        
        Args:
            content: Document content
        
        Returns:
            Unique ID string
        """
        # Use SHA256 hash of content for deterministic IDs
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the current collection
        
        Returns:
            Collection statistics
        """
        try:
            count = self.collection.count()
            
            # Get sample of documents to analyze
            sample = self.collection.get(limit=100)
            
            stats = {
                "collection_name": self.collection_name,
                "document_count": count,
                "persist_path": self.persist_path
            }
            
            # Analyze metadata fields if documents exist
            if sample.get("metadatas"):
                metadata_keys = set()
                for metadata in sample["metadatas"]:
                    if metadata:
                        metadata_keys.update(metadata.keys())
                stats["metadata_fields"] = list(metadata_keys)
            
            return stats
        except Exception as e:
            logger.error(f"Failed to get collection stats: {str(e)}")
            return {
                "collection_name": self.collection_name,
                "document_count": 0,
                "error": str(e)
            }
    
    def clear_collection(self) -> bool:
        """
        Clear all documents from the current collection
        
        Returns:
            True if cleared successfully
        """
        try:
            # Delete and recreate the collection
            self.client.delete_collection(self.collection_name)
            self.collection = self.get_or_create_collection(self.collection_name)
            logger.warning(f"Cleared collection: {self.collection_name}")
            return True
        except Exception as e:
            logger.error(f"Failed to clear collection: {str(e)}")
            return False
    
    def backup_collection(self, backup_path: str = None) -> str:
        """
        Backup the current collection to a file
        
        Args:
            backup_path: Path for backup file (auto-generated if not provided)
        
        Returns:
            Path to backup file
        """
        import json
        
        if not backup_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{self.persist_path}/backups/{self.collection_name}_{timestamp}.json"
        
        # Ensure backup directory exists
        Path(backup_path).parent.mkdir(parents=True, exist_ok=True)
        
        try:
            # Get all documents
            all_docs = self.collection.get()
            
            # Save to JSON
            backup_data = {
                "collection_name": self.collection_name,
                "timestamp": datetime.now().isoformat(),
                "document_count": len(all_docs.get("ids", [])),
                "data": all_docs
            }
            
            with open(backup_path, 'w') as f:
                json.dump(backup_data, f, indent=2, default=str)
            
            logger.info(f"Collection backed up to {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Failed to backup collection: {str(e)}")
            return ""
    
    def restore_collection(self, backup_path: str) -> bool:
        """
        Restore a collection from backup
        
        Args:
            backup_path: Path to backup file
        
        Returns:
            True if restored successfully
        """
        import json
        
        try:
            with open(backup_path, 'r') as f:
                backup_data = json.load(f)
            
            # Clear current collection
            self.clear_collection()
            
            # Restore documents
            data = backup_data.get("data", {})
            if data.get("ids"):
                self.collection.add(
                    ids=data["ids"],
                    documents=data.get("documents", []),
                    metadatas=data.get("metadatas", [])
                )
                
                logger.info(f"Restored {len(data['ids'])} documents from backup")
                return True
            else:
                logger.warning("No documents in backup file")
                return True
                
        except Exception as e:
            logger.error(f"Failed to restore collection: {str(e)}")
            return False
