"""
Document Ingestion Manager

Coordinates document parsing, embedding generation, and storage in ChromaDB.
Provides pipeline for processing single documents or batches with progress tracking.
"""

import os
import hashlib
import json
from pathlib import Path
from typing import List, Dict, Any, Optional, Union, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# Local imports
from .document_parser import (
    DocumentParser, 
    ParsedDocument, 
    DocumentChunk,
    DocumentType
)

# Embedding and storage
from sentence_transformers import SentenceTransformer
from ..database.chromadb_manager import ChromaDBManager

# LLM providers for advanced processing
from ..llm import LLMProviderManager, create_default_manager

# Logging
import logging

logger = logging.getLogger(__name__)


class ProcessingStatus(Enum):
    """Document processing status."""
    PENDING = "pending"
    PARSING = "parsing"
    EMBEDDING = "embedding"
    STORING = "storing"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class ProcessingResult:
    """Result of document processing."""
    file_path: str
    status: ProcessingStatus
    document_id: Optional[str] = None
    chunks_processed: int = 0
    embeddings_created: int = 0
    processing_time: Optional[float] = None
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class IngestionConfig:
    """Configuration for document ingestion."""
    # Parsing settings
    chunk_size: int = 1000
    chunk_overlap: int = 200
    extract_images: bool = True
    extract_tables: bool = True
    
    # Embedding settings
    embedding_model: str = "sentence-transformers/all-mpnet-base-v2"
    embedding_batch_size: int = 32
    
    # Storage settings
    collection_name: str = "documents"
    persistence_directory: str = "./data/chromadb"
    
    # Processing settings
    use_parallel: bool = True
    max_workers: int = 4
    skip_existing: bool = True
    
    # Advanced processing
    use_llm_enhancement: bool = False
    llm_provider: Optional[str] = None
    llm_model: Optional[str] = None
    
    # Callbacks
    progress_callback: Optional[Callable] = None


class DocumentIngestionManager:
    """Manages the complete document ingestion pipeline."""
    
    def __init__(self, config: Optional[IngestionConfig] = None):
        """
        Initialize the ingestion manager.
        
        Args:
            config: Configuration for ingestion pipeline
        """
        self.config = config or IngestionConfig()
        
        # Initialize components
        self.parser = DocumentParser(
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
            extract_images=self.config.extract_images,
            extract_tables=self.config.extract_tables
        )
        
        # Initialize embedding model
        logger.info(f"Loading embedding model: {self.config.embedding_model}")
        self.embedding_model = SentenceTransformer(self.config.embedding_model)
        
        # Initialize ChromaDB
        self.chromadb = ChromaDBManager(
            persist_directory=self.config.persistence_directory,
            collection_name=self.config.collection_name
        )
        
        # Initialize LLM manager if needed
        self.llm_manager = None
        if self.config.use_llm_enhancement:
            try:
                self.llm_manager = create_default_manager()
                if self.config.llm_provider:
                    self.llm_manager.set_primary_provider(self.config.llm_provider)
            except Exception as e:
                logger.warning(f"Could not initialize LLM manager: {e}")
                self.config.use_llm_enhancement = False
        
        # Processing tracking
        self.processing_history = []
        self.current_batch = []
    
    def ingest_document(self, 
                        file_path: Union[str, Path],
                        metadata: Optional[Dict[str, Any]] = None) -> ProcessingResult:
        """
        Ingest a single document.
        
        Args:
            file_path: Path to the document
            metadata: Additional metadata to store with document
            
        Returns:
            ProcessingResult with status and details
        """
        file_path = Path(file_path)
        start_time = datetime.now()
        
        result = ProcessingResult(
            file_path=str(file_path),
            status=ProcessingStatus.PENDING
        )
        
        try:
            # Generate document ID from file path
            document_id = self._generate_document_id(file_path)
            result.document_id = document_id
            
            # Check if document already exists
            if self.config.skip_existing and self._document_exists(document_id):
                result.status = ProcessingStatus.SKIPPED
                result.metadata['reason'] = 'Document already in database'
                return result
            
            # Step 1: Parse document
            result.status = ProcessingStatus.PARSING
            self._update_progress(f"Parsing: {file_path.name}")
            
            parsed_doc = self.parser.parse(file_path)
            
            if parsed_doc.errors:
                logger.warning(f"Parsing errors for {file_path}: {parsed_doc.errors}")
                result.metadata['parsing_errors'] = parsed_doc.errors
            
            # Step 2: Enhance with LLM if configured
            if self.config.use_llm_enhancement and self.llm_manager:
                parsed_doc = self._enhance_with_llm(parsed_doc)
            
            # Step 3: Generate embeddings
            result.status = ProcessingStatus.EMBEDDING
            self._update_progress(f"Generating embeddings: {file_path.name}")
            
            chunks_with_embeddings = self._generate_embeddings(parsed_doc.chunks)
            result.embeddings_created = len(chunks_with_embeddings)
            
            # Step 4: Store in ChromaDB
            result.status = ProcessingStatus.STORING
            self._update_progress(f"Storing in database: {file_path.name}")
            
            self._store_document(
                document_id=document_id,
                parsed_doc=parsed_doc,
                chunks=chunks_with_embeddings,
                additional_metadata=metadata
            )
            
            result.chunks_processed = len(parsed_doc.chunks)
            result.status = ProcessingStatus.COMPLETED
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds()
            result.processing_time = processing_time
            
            # Add to history
            self.processing_history.append(result)
            
            logger.info(f"Successfully ingested {file_path.name}: "
                       f"{result.chunks_processed} chunks in {processing_time:.2f}s")
        
        except Exception as e:
            result.status = ProcessingStatus.FAILED
            result.error_message = str(e)
            logger.error(f"Failed to ingest {file_path}: {e}")
            self.processing_history.append(result)
        
        return result
    
    def ingest_batch(self,
                    file_paths: List[Union[str, Path]],
                    metadata: Optional[Dict[str, Any]] = None) -> List[ProcessingResult]:
        """
        Ingest multiple documents.
        
        Args:
            file_paths: List of document paths
            metadata: Additional metadata for all documents
            
        Returns:
            List of ProcessingResult objects
        """
        results = []
        self.current_batch = file_paths.copy()
        
        if self.config.use_parallel and len(file_paths) > 1:
            # Parallel processing
            with ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
                futures = []
                for file_path in file_paths:
                    future = executor.submit(self.ingest_document, file_path, metadata)
                    futures.append(future)
                
                for future in futures:
                    results.append(future.result())
        else:
            # Sequential processing
            for file_path in file_paths:
                result = self.ingest_document(file_path, metadata)
                results.append(result)
        
        self.current_batch = []
        return results
    
    async def ingest_document_async(self,
                                   file_path: Union[str, Path],
                                   metadata: Optional[Dict[str, Any]] = None) -> ProcessingResult:
        """
        Asynchronously ingest a document.
        
        Args:
            file_path: Path to the document
            metadata: Additional metadata
            
        Returns:
            ProcessingResult
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.ingest_document, file_path, metadata)
    
    def _generate_document_id(self, file_path: Path) -> str:
        """Generate unique document ID from file path."""
        # Create hash from absolute path
        path_str = str(file_path.absolute())
        hash_object = hashlib.md5(path_str.encode())
        return hash_object.hexdigest()
    
    def _document_exists(self, document_id: str) -> bool:
        """Check if document already exists in database."""
        try:
            # Query ChromaDB for document
            results = self.chromadb.search(
                query_text=document_id,
                n_results=1,
                where={"document_id": document_id}
            )
            return len(results['documents']) > 0
        except:
            return False
    
    def _generate_embeddings(self, chunks: List[DocumentChunk]) -> List[DocumentChunk]:
        """Generate embeddings for document chunks."""
        if not chunks:
            return chunks
        
        # Extract text from chunks
        texts = [chunk.content for chunk in chunks]
        
        # Generate embeddings in batches
        embeddings = []
        batch_size = self.config.embedding_batch_size
        
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_embeddings = self.embedding_model.encode(
                batch_texts,
                convert_to_tensor=False,
                show_progress_bar=False
            )
            embeddings.extend(batch_embeddings)
        
        # Add embeddings to chunks
        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = embedding.tolist()
        
        return chunks
    
    def _store_document(self,
                       document_id: str,
                       parsed_doc: ParsedDocument,
                       chunks: List[DocumentChunk],
                       additional_metadata: Optional[Dict[str, Any]] = None):
        """Store document and chunks in ChromaDB."""
        
        # Prepare data for ChromaDB
        documents = []
        embeddings = []
        metadatas = []
        ids = []
        
        for chunk in chunks:
            # Create chunk ID
            chunk_id = f"{document_id}_{chunk.chunk_index}"
            
            # Prepare metadata
            chunk_metadata = {
                "document_id": document_id,
                "document_type": parsed_doc.metadata.document_type.value,
                "file_name": parsed_doc.metadata.file_name,
                "file_path": parsed_doc.metadata.file_path,
                "chunk_index": chunk.chunk_index,
                "chunk_type": chunk.chunk_type,
                "word_count": len(chunk.content.split()),
                "created_at": datetime.now().isoformat()
            }
            
            # Add document metadata
            if parsed_doc.metadata.title:
                chunk_metadata["title"] = parsed_doc.metadata.title
            if parsed_doc.metadata.author:
                chunk_metadata["author"] = parsed_doc.metadata.author
            if chunk.page_number:
                chunk_metadata["page_number"] = chunk.page_number
            if chunk.section_title:
                chunk_metadata["section_title"] = chunk.section_title
            
            # Add additional metadata
            if additional_metadata:
                chunk_metadata.update(additional_metadata)
            
            # Add chunk-specific metadata
            chunk_metadata.update(chunk.metadata)
            
            # Append to lists
            documents.append(chunk.content)
            embeddings.append(chunk.embedding)
            metadatas.append(chunk_metadata)
            ids.append(chunk_id)
        
        # Store in ChromaDB
        self.chromadb.add_documents(
            documents=documents,
            metadatas=metadatas,
            ids=ids,
            embeddings=embeddings
        )
        
        logger.info(f"Stored {len(chunks)} chunks for document {document_id}")
    
    def _enhance_with_llm(self, parsed_doc: ParsedDocument) -> ParsedDocument:
        """
        Enhance parsed document with LLM processing.
        
        This could include:
        - Summarization
        - Key point extraction
        - Question generation
        - Entity extraction
        """
        try:
            # Example: Generate summary for long documents
            if parsed_doc.metadata.word_count and parsed_doc.metadata.word_count > 1000:
                summary_prompt = f"""Provide a concise summary of this document:
                
                Title: {parsed_doc.metadata.title or 'Unknown'}
                Content (first 2000 chars): {parsed_doc.content[:2000]}...
                
                Summary:"""
                
                # Use LLM to generate summary
                # This would use the llm_manager to generate a summary
                # For now, just add a placeholder
                parsed_doc.metadata.custom_metadata['ai_summary'] = "AI summary would be generated here"
        
        except Exception as e:
            logger.warning(f"LLM enhancement failed: {e}")
        
        return parsed_doc
    
    def _update_progress(self, message: str):
        """Update progress callback if configured."""
        if self.config.progress_callback:
            try:
                self.config.progress_callback(message)
            except:
                pass
    
    def search_documents(self,
                        query: str,
                        n_results: int = 10,
                        filter_criteria: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Search for documents using semantic search.
        
        Args:
            query: Search query
            n_results: Number of results to return
            filter_criteria: Metadata filters
            
        Returns:
            Search results from ChromaDB
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode(query).tolist()
        
        # Search in ChromaDB
        results = self.chromadb.search(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=filter_criteria
        )
        
        return results
    
    def get_processing_stats(self) -> Dict[str, Any]:
        """Get statistics about processed documents."""
        stats = {
            "total_processed": len(self.processing_history),
            "successful": len([r for r in self.processing_history if r.status == ProcessingStatus.COMPLETED]),
            "failed": len([r for r in self.processing_history if r.status == ProcessingStatus.FAILED]),
            "skipped": len([r for r in self.processing_history if r.status == ProcessingStatus.SKIPPED]),
            "total_chunks": sum(r.chunks_processed for r in self.processing_history),
            "total_embeddings": sum(r.embeddings_created for r in self.processing_history),
            "average_processing_time": None
        }
        
        # Calculate average processing time
        completed_with_time = [r.processing_time for r in self.processing_history 
                               if r.status == ProcessingStatus.COMPLETED and r.processing_time]
        if completed_with_time:
            stats["average_processing_time"] = sum(completed_with_time) / len(completed_with_time)
        
        return stats
    
    def clear_collection(self):
        """Clear the ChromaDB collection."""
        self.chromadb.clear_collection()
        logger.info(f"Cleared collection: {self.config.collection_name}")
    
    def export_metadata(self, output_path: Union[str, Path]):
        """Export document metadata to JSON file."""
        output_path = Path(output_path)
        
        metadata = {
            "export_date": datetime.now().isoformat(),
            "config": {
                "chunk_size": self.config.chunk_size,
                "chunk_overlap": self.config.chunk_overlap,
                "embedding_model": self.config.embedding_model,
                "collection_name": self.config.collection_name
            },
            "stats": self.get_processing_stats(),
            "documents": []
        }
        
        # Add processed documents
        for result in self.processing_history:
            if result.status == ProcessingStatus.COMPLETED:
                metadata["documents"].append({
                    "file_path": result.file_path,
                    "document_id": result.document_id,
                    "chunks": result.chunks_processed,
                    "processing_time": result.processing_time
                })
        
        # Save to file
        with open(output_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Exported metadata to {output_path}")
