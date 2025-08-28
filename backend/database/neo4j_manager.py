"""
Neo4j Database Manager
Handles graph database operations for knowledge representation
"""

import os
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from neo4j import GraphDatabase, Transaction
from neo4j.exceptions import Neo4jError
import json

logger = logging.getLogger(__name__)


class Neo4jManager:
    """Manager for Neo4j graph database operations"""
    
    def __init__(self, uri: str = None, user: str = None, password: str = None):
        """
        Initialize Neo4j connection
        
        Args:
            uri: Neo4j URI (defaults to env variable NEO4J_URI)
            user: Neo4j username (defaults to env variable NEO4J_USER)
            password: Neo4j password (defaults to env variable NEO4J_PASSWORD)
        """
        self.uri = uri or os.getenv('NEO4J_URI', 'bolt://localhost:7687')
        self.user = user or os.getenv('NEO4J_USER', 'neo4j')
        self.password = password or os.getenv('NEO4J_PASSWORD', 'multimodal123!')
        self.driver = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Neo4j"""
        try:
            self.driver = GraphDatabase.driver(
                self.uri, 
                auth=(self.user, self.password)
            )
            # Verify connection
            with self.driver.session() as session:
                session.run("RETURN 1")
            logger.info(f"Connected to Neo4j at {self.uri}")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {str(e)}")
            raise
    
    def close(self):
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
            logger.info("Neo4j connection closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
    
    # Entity Operations
    
    def create_entity(self, entity_id: str, name: str, entity_type: str, 
                     properties: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create an entity node in the graph
        
        Args:
            entity_id: Unique identifier for the entity
            name: Name of the entity
            entity_type: Type of entity (e.g., 'person', 'organization', 'concept')
            properties: Additional properties for the entity
        
        Returns:
            Created entity data
        """
        properties = properties or {}
        properties.update({
            'id': entity_id,
            'name': name,
            'type': entity_type,
            'created_at': datetime.now().isoformat()
        })
        
        with self.driver.session() as session:
            result = session.run(
                """
                MERGE (e:Entity {id: $id})
                SET e += $properties
                RETURN e
                """,
                id=entity_id,
                properties=properties
            )
            record = result.single()
            return dict(record['e']) if record else None
    
    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """
        Get an entity by ID
        
        Args:
            entity_id: Unique identifier of the entity
        
        Returns:
            Entity data or None if not found
        """
        with self.driver.session() as session:
            result = session.run(
                "MATCH (e:Entity {id: $id}) RETURN e",
                id=entity_id
            )
            record = result.single()
            return dict(record['e']) if record else None
    
    def search_entities(self, query: str = None, entity_type: str = None, 
                       limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for entities by name or type
        
        Args:
            query: Text to search in entity names
            entity_type: Filter by entity type
            limit: Maximum number of results
        
        Returns:
            List of matching entities
        """
        cypher_query = "MATCH (e:Entity) WHERE 1=1"
        params = {'limit': limit}
        
        if query:
            cypher_query += " AND toLower(e.name) CONTAINS toLower($query)"
            params['query'] = query
        
        if entity_type:
            cypher_query += " AND e.type = $entity_type"
            params['entity_type'] = entity_type
        
        cypher_query += " RETURN e LIMIT $limit"
        
        with self.driver.session() as session:
            result = session.run(cypher_query, **params)
            return [dict(record['e']) for record in result]
    
    # Relationship Operations
    
    def create_relationship(self, from_id: str, to_id: str, rel_type: str,
                          properties: Dict[str, Any] = None) -> bool:
        """
        Create a relationship between two entities
        
        Args:
            from_id: Source entity ID
            to_id: Target entity ID
            rel_type: Type of relationship
            properties: Additional relationship properties
        
        Returns:
            True if relationship created successfully
        """
        properties = properties or {}
        properties['created_at'] = datetime.now().isoformat()
        
        with self.driver.session() as session:
            result = session.run(
                f"""
                MATCH (from:Entity {{id: $from_id}})
                MATCH (to:Entity {{id: $to_id}})
                MERGE (from)-[r:{rel_type}]->(to)
                SET r += $properties
                RETURN r
                """,
                from_id=from_id,
                to_id=to_id,
                properties=properties
            )
            return result.single() is not None
    
    def get_relationships(self, entity_id: str, direction: str = 'both') -> List[Dict[str, Any]]:
        """
        Get all relationships for an entity
        
        Args:
            entity_id: Entity ID
            direction: 'incoming', 'outgoing', or 'both'
        
        Returns:
            List of relationships with connected entities
        """
        if direction == 'incoming':
            cypher = """
                MATCH (other:Entity)-[r]->(e:Entity {id: $id})
                RETURN type(r) as type, properties(r) as props, 
                       other.id as other_id, other.name as other_name, 'incoming' as direction
            """
        elif direction == 'outgoing':
            cypher = """
                MATCH (e:Entity {id: $id})-[r]->(other:Entity)
                RETURN type(r) as type, properties(r) as props,
                       other.id as other_id, other.name as other_name, 'outgoing' as direction
            """
        else:
            cypher = """
                MATCH (e:Entity {id: $id})-[r]-(other:Entity)
                RETURN type(r) as type, properties(r) as props,
                       other.id as other_id, other.name as other_name,
                       CASE
                         WHEN startNode(r) = e THEN 'outgoing'
                         ELSE 'incoming'
                       END as direction
            """
        
        with self.driver.session() as session:
            result = session.run(cypher, id=entity_id)
            return [dict(record) for record in result]
    
    # Memory Operations
    
    def store_memory(self, memory_id: str, user_id: str, content: str,
                    memory_type: str, metadata: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Store a memory node with connections to user and entities
        
        Args:
            memory_id: Unique identifier for the memory
            user_id: ID of the user associated with the memory
            content: Memory content
            memory_type: Type of memory (episodic, semantic, procedural)
            metadata: Additional metadata
        
        Returns:
            Created memory data
        """
        properties = metadata or {}
        properties.update({
            'id': memory_id,
            'content': content,
            'type': memory_type,
            'created_at': datetime.now().isoformat()
        })
        
        with self.driver.session() as session:
            # Create memory and connect to user
            result = session.run(
                """
                MERGE (u:User {id: $user_id})
                CREATE (m:Memory $properties)
                CREATE (u)-[:HAS_MEMORY]->(m)
                RETURN m
                """,
                user_id=user_id,
                properties=properties
            )
            record = result.single()
            return dict(record['m']) if record else None
    
    def get_memories(self, user_id: str, memory_type: str = None, 
                     limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get memories for a user
        
        Args:
            user_id: User ID
            memory_type: Filter by memory type
            limit: Maximum number of results
        
        Returns:
            List of memories
        """
        cypher = """
            MATCH (u:User {id: $user_id})-[:HAS_MEMORY]->(m:Memory)
            WHERE 1=1
        """
        params = {'user_id': user_id, 'limit': limit}
        
        if memory_type:
            cypher += " AND m.type = $memory_type"
            params['memory_type'] = memory_type
        
        cypher += " RETURN m ORDER BY m.created_at DESC LIMIT $limit"
        
        with self.driver.session() as session:
            result = session.run(cypher, **params)
            return [dict(record['m']) for record in result]
    
    # Graph Analysis
    
    def find_path(self, from_id: str, to_id: str, max_hops: int = 5) -> Optional[List[Dict[str, Any]]]:
        """
        Find shortest path between two entities
        
        Args:
            from_id: Starting entity ID
            to_id: Target entity ID
            max_hops: Maximum path length
        
        Returns:
            Path as list of nodes and relationships
        """
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH path = shortestPath(
                    (from:Entity {id: $from_id})-[*..%d]-(to:Entity {id: $to_id})
                )
                RETURN nodes(path) as nodes, relationships(path) as relationships
                """ % max_hops,
                from_id=from_id,
                to_id=to_id
            )
            record = result.single()
            if record:
                return {
                    'nodes': [dict(node) for node in record['nodes']],
                    'relationships': [
                        {
                            'type': rel.type,
                            'properties': dict(rel)
                        } for rel in record['relationships']
                    ]
                }
            return None
    
    def get_subgraph(self, entity_id: str, depth: int = 2) -> Dict[str, Any]:
        """
        Get subgraph around an entity up to specified depth
        
        Args:
            entity_id: Center entity ID
            depth: How many hops to include
        
        Returns:
            Subgraph with nodes and relationships
        """
        with self.driver.session() as session:
            result = session.run(
                f"""
                MATCH (center:Entity {{id: $entity_id}})
                CALL apoc.path.subgraphAll(center, {{
                    maxLevel: $depth,
                    relationshipFilter: '>'
                }})
                YIELD nodes, relationships
                RETURN nodes, relationships
                """,
                entity_id=entity_id,
                depth=depth
            )
            record = result.single()
            if record:
                return {
                    'nodes': [dict(node) for node in record['nodes']],
                    'relationships': [
                        {
                            'type': rel.type,
                            'start': rel.start_node['id'],
                            'end': rel.end_node['id'],
                            'properties': dict(rel)
                        } for rel in record['relationships']
                    ]
                }
            return {'nodes': [], 'relationships': []}
    
    # Utility Methods
    
    def execute_query(self, cypher: str, parameters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Execute arbitrary Cypher query
        
        Args:
            cypher: Cypher query string
            parameters: Query parameters
        
        Returns:
            Query results as list of dictionaries
        """
        parameters = parameters or {}
        with self.driver.session() as session:
            result = session.run(cypher, **parameters)
            return [dict(record) for record in result]
    
    def clear_database(self):
        """Clear all nodes and relationships (use with caution!)"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
            logger.warning("Database cleared!")
    
    def get_statistics(self) -> Dict[str, int]:
        """Get database statistics"""
        with self.driver.session() as session:
            stats = {}
            
            # Count entities by type
            result = session.run("""
                MATCH (e:Entity)
                RETURN e.type as type, COUNT(e) as count
            """)
            stats['entities_by_type'] = {
                record['type']: record['count'] for record in result
            }
            
            # Count total entities
            result = session.run("MATCH (e:Entity) RETURN COUNT(e) as count")
            stats['total_entities'] = result.single()['count']
            
            # Count relationships
            result = session.run("MATCH ()-[r]->() RETURN COUNT(r) as count")
            stats['total_relationships'] = result.single()['count']
            
            # Count memories
            result = session.run("MATCH (m:Memory) RETURN COUNT(m) as count")
            stats['total_memories'] = result.single()['count']
            
            return stats
