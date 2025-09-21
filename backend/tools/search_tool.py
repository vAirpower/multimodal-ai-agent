"""
Search Tool Implementation

Provides search functionality using ChromaDB and Neo4j.
"""

import logging
from typing import Dict, Any, Optional, List

from .base_tool import BaseTool, ToolConfig, ToolResult, ToolStatus


logger = logging.getLogger(__name__)


class SearchTool(BaseTool):
    """Tool for searching in vector stores and graph databases."""
    
    def __init__(
        self,
        config: Optional[ToolConfig] = None,
        vector_store=None,
        graph_store=None
    ):
        """
        Initialize the search tool.
        
        Args:
            config: Tool configuration
            vector_store: ChromaDB manager instance
            graph_store: Neo4j manager instance
        """
        super().__init__(config)
        self.vector_store = vector_store
        self.graph_store = graph_store
        
    def _get_default_config(self) -> ToolConfig:
        """Get default configuration."""
        return ToolConfig(
            name="search",
            description="Search for information in vector database and knowledge graph",
            parameters_schema={
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Search query"
                    },
                    "search_type": {
                        "type": "string",
                        "enum": ["vector", "graph", "hybrid"],
                        "description": "Type of search to perform",
                        "default": "vector"
                    },
                    "n_results": {
                        "type": "integer",
                        "description": "Number of results to return",
                        "default": 5
                    },
                    "filters": {
                        "type": "object",
                        "description": "Optional filters for search"
                    }
                },
                "required": ["query"]
            }
        )
        
    async def _execute_impl(self, **kwargs) -> ToolResult:
        """
        Execute search.
        
        Args:
            **kwargs: Search parameters
            
        Returns:
            Search results
        """
        query = kwargs.get("query", "")
        search_type = kwargs.get("search_type", "vector")
        n_results = kwargs.get("n_results", 5)
        filters = kwargs.get("filters", {})
        
        results = {
            "query": query,
            "search_type": search_type,
            "results": []
        }
        
        try:
            if search_type == "vector" or search_type == "hybrid":
                if self.vector_store:
                    # Perform vector search
                    vector_results = self.vector_store.search(
                        query_text=query,
                        n_results=n_results,
                        where=filters if filters else None
                    )
                    
                    # Format results
                    if vector_results and "documents" in vector_results:
                        for docs, distances, metadatas in zip(
                            vector_results.get("documents", []),
                            vector_results.get("distances", []),
                            vector_results.get("metadatas", [])
                        ):
                            for doc, distance, metadata in zip(docs, distances, metadatas):
                                results["results"].append({
                                    "type": "vector",
                                    "content": doc,
                                    "score": 1.0 - distance,  # Convert distance to similarity
                                    "metadata": metadata
                                })
                else:
                    logger.warning("Vector store not available")
                    
            if search_type == "graph" or search_type == "hybrid":
                if self.graph_store:
                    # Perform graph search
                    try:
                        # Search for entities
                        cypher_query = """
                        MATCH (n)
                        WHERE toLower(n.name) CONTAINS toLower($query)
                           OR toLower(n.content) CONTAINS toLower($query)
                        RETURN n
                        LIMIT $limit
                        """
                        
                        graph_results = self.graph_store.execute_query(
                            cypher_query,
                            {"query": query, "limit": n_results}
                        )
                        
                        for record in graph_results:
                            node = record.get("n", {})
                            results["results"].append({
                                "type": "graph",
                                "content": node.get("content", ""),
                                "metadata": {
                                    "name": node.get("name", ""),
                                    "type": node.get("type", ""),
                                    "id": node.get("id", "")
                                }
                            })
                    except Exception as e:
                        logger.warning(f"Graph search failed: {str(e)}")
                else:
                    logger.warning("Graph store not available")
                    
            # Sort results by relevance if hybrid
            if search_type == "hybrid" and results["results"]:
                results["results"] = sorted(
                    results["results"],
                    key=lambda x: x.get("score", 0),
                    reverse=True
                )[:n_results]
                
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data=results,
                metadata={"total_results": len(results["results"])}
            )
            
        except Exception as e:
            logger.error(f"Search failed: {str(e)}")
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error=str(e)
            )
            
    async def search_similar(
        self,
        text: str,
        n_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Convenience method for similarity search.
        
        Args:
            text: Text to search for similar content
            n_results: Number of results
            
        Returns:
            List of similar documents
        """
        result = await self.execute({
            "query": text,
            "search_type": "vector",
            "n_results": n_results
        })
        
        if result.success:
            return result.data.get("results", [])
        return []
        
    async def search_entities(
        self,
        entity_name: str,
        entity_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Search for entities in the graph.
        
        Args:
            entity_name: Name of entity to search
            entity_type: Optional entity type filter
            
        Returns:
            List of matching entities
        """
        filters = {}
        if entity_type:
            filters["type"] = entity_type
            
        result = await self.execute({
            "query": entity_name,
            "search_type": "graph",
            "filters": filters
        })
        
        if result.success:
            return result.data.get("results", [])
        return []
