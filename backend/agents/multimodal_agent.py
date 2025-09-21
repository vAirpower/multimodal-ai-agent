"""
Multimodal Agent Implementation

Concrete implementation of the agent that handles text, images, and documents
using the LLM providers, memory system, and ingestion pipeline.
"""

import json
import logging
from typing import Dict, List, Any, Optional, Union
from pathlib import Path
import base64
from io import BytesIO

from .base_agent import BaseAgent, AgentConfig, AgentState, AgentMessage
from llm.provider_manager import LLMProviderManager
from memory.mem0_manager import Mem0MemoryManager
from ingestion.ingestion_manager import DocumentIngestionManager
from database.chromadb_manager import ChromaDBManager


logger = logging.getLogger(__name__)


class MultimodalAgent(BaseAgent):
    """
    Multimodal agent capable of processing text, images, and documents.
    Integrates with LLM providers, memory, and vector stores.
    """
    
    def __init__(
        self, 
        config: Optional[AgentConfig] = None,
        llm_manager: Optional[LLMProviderManager] = None,
        memory_manager: Optional[Mem0MemoryManager] = None,
        ingestion_manager: Optional[DocumentIngestionManager] = None,
        vector_store: Optional[ChromaDBManager] = None
    ):
        """
        Initialize the multimodal agent.
        
        Args:
            config: Agent configuration
            llm_manager: LLM provider manager
            memory_manager: Memory manager
            ingestion_manager: Document ingestion manager
            vector_store: Vector store manager
        """
        super().__init__(config)
        
        # Initialize managers
        self.llm_manager = llm_manager or LLMProviderManager()
        self.memory_manager = memory_manager
        self.ingestion_manager = ingestion_manager
        self.vector_store = vector_store
        
        # Initialize system prompt
        if not self.config.system_prompt:
            self.config.system_prompt = self._get_default_system_prompt()
            
        logger.info("Multimodal agent initialized")
        
    def _get_default_system_prompt(self) -> str:
        """Get the default system prompt for the agent."""
        return """You are a helpful multimodal AI assistant with the following capabilities:

1. **Text Processing**: Answer questions, provide explanations, and engage in conversations.
2. **Document Analysis**: Parse and understand various document formats (PDF, Word, PPT, etc.).
3. **Image Understanding**: Analyze images and extract information from visual content.
4. **Memory**: Remember information from previous conversations and retrieve relevant context.
5. **Tool Use**: Execute tools to search information, perform calculations, or interact with external systems.

You should:
- Be helpful, accurate, and concise in your responses
- Use your memory to provide contextual answers
- Ask clarifying questions when needed
- Admit when you don't know something
- Use tools appropriately to enhance your responses

Current conversation context will be provided when relevant."""
        
    async def think(self, query: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Process and understand the user query.
        
        Args:
            query: User input/query
            context: Additional context for processing
            
        Returns:
            Thought process and plan
        """
        logger.debug(f"Thinking about query: {query[:100]}...")
        
        # Retrieve relevant memory if enabled
        memory_context = ""
        if self.config.enable_memory and self.memory_manager:
            try:
                memories = await self.memory_manager.search_memories(
                    query=query,
                    user_id=context.get("user_id", "default") if context else "default",
                    limit=5
                )
                if memories:
                    memory_context = "\n\nRelevant memories:\n"
                    for mem in memories:
                        memory_context += f"- {mem.get('content', '')}\n"
            except Exception as e:
                logger.warning(f"Memory retrieval failed: {str(e)}")
                
        # Search vector store for relevant documents
        document_context = ""
        if self.vector_store:
            try:
                results = self.vector_store.search(query, n_results=3)
                if results and results.get("documents"):
                    document_context = "\n\nRelevant documents:\n"
                    for docs in results["documents"]:
                        for doc in docs[:2]:  # Limit to avoid context overflow
                            document_context += f"- {doc[:200]}...\n"
            except Exception as e:
                logger.warning(f"Vector search failed: {str(e)}")
                
        # Build the thinking prompt
        thinking_prompt = f"""{self.config.system_prompt}

User Query: {query}
{memory_context}
{document_context}

Based on the query and available context, determine:
1. What is the user asking for?
2. Do I need to use any tools to answer this?
3. Can I provide a complete answer now, or do I need more information?

Respond with a JSON object containing:
- "reasoning": Your reasoning process
- "needs_tools": Boolean indicating if tools are needed
- "tools_to_use": List of tool names if needed
- "complete": Boolean indicating if you can provide a complete answer now
- "response": The response to the user if complete
- "next_action": What to do next if not complete
"""
        
        # Get LLM response
        try:
            # Build messages for LLM
            messages = [
                {"role": "system", "content": self.config.system_prompt},
                {"role": "user", "content": thinking_prompt}
            ]
            
            # Add conversation history if available
            if len(self.conversation_history) > 0:
                # Include last few exchanges for context
                for msg in self.conversation_history[-4:]:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })
                    
            # Call LLM
            # Create LLM request
            from llm.base_provider import LLMRequest
            
            llm_request = LLMRequest(
                messages=messages,
                model=self.config.model,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            response = await self.llm_manager.complete_async(llm_request)
            
            # Parse response
            try:
                # Extract JSON from response - LLMResponse object has .content attribute
                response_text = response.content if hasattr(response, 'content') else str(response)
                
                # Try to find JSON in the response
                import re
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    thought = json.loads(json_match.group())
                else:
                    # Fallback: Create structured response from text
                    thought = {
                        "reasoning": response_text,
                        "needs_tools": False,
                        "complete": True,
                        "response": response_text
                    }
            except json.JSONDecodeError:
                # If JSON parsing fails, treat as complete text response
                thought = {
                    "reasoning": "Direct response",
                    "needs_tools": False,
                    "complete": True,
                    "response": response_text
                }
                
            return thought
            
        except Exception as e:
            logger.error(f"Thinking failed: {str(e)}")
            return {
                "reasoning": "Error occurred during thinking",
                "needs_tools": False,
                "complete": True,
                "response": f"I encountered an error: {str(e)}",
                "error": str(e)
            }
            
    async def act(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute actions based on the plan.
        
        Args:
            plan: Action plan from thinking phase
            
        Returns:
            Action results
        """
        logger.debug("Acting on plan")
        
        # Check if tools are needed
        if not plan.get("needs_tools", False):
            return {
                "action": "no_action",
                "result": "No tools needed"
            }
            
        # Execute tools
        tools_to_use = plan.get("tools_to_use", [])
        results = []
        
        for tool_name in tools_to_use:
            if tool_name in self.tools:
                try:
                    tool = self.tools[tool_name]
                    # Execute tool (assuming tools have an async execute method)
                    if hasattr(tool, 'execute'):
                        result = await tool.execute(plan)
                    else:
                        result = {"error": f"Tool {tool_name} has no execute method"}
                    results.append({
                        "tool": tool_name,
                        "result": result
                    })
                except Exception as e:
                    logger.error(f"Tool {tool_name} execution failed: {str(e)}")
                    results.append({
                        "tool": tool_name,
                        "error": str(e)
                    })
            else:
                logger.warning(f"Tool {tool_name} not found")
                results.append({
                    "tool": tool_name,
                    "error": "Tool not found"
                })
                
        return {
            "action": "tool_execution",
            "tools_used": tools_to_use,
            "results": results
        }
        
    async def observe(self, action_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Observe and evaluate action results.
        
        Args:
            action_results: Results from action execution
            
        Returns:
            Observations and next steps
        """
        logger.debug("Observing action results")
        
        # If no action was taken, observation is simple
        if action_results.get("action") == "no_action":
            return {
                "observation": "No action taken",
                "continue": False
            }
            
        # Analyze tool results
        tool_results = action_results.get("results", [])
        
        # Build observation prompt
        observation_prompt = f"""Analyze the following tool execution results and determine next steps:

Tool Results:
{json.dumps(tool_results, indent=2)}

Determine:
1. Were the tool executions successful?
2. Do we have enough information to answer the user's query?
3. Do we need to run more tools or iterations?

Respond with a JSON object containing:
- "observation": Summary of what was observed
- "sufficient": Boolean indicating if we have sufficient information
- "continue": Boolean indicating if we should continue iterating
- "next_step": What to do next if continuing
"""
        
        try:
            # Call LLM for observation
            messages = [
                {"role": "system", "content": "You are analyzing tool execution results."},
                {"role": "user", "content": observation_prompt}
            ]
            
            # Create LLM request
            from llm.base_provider import LLMRequest
            
            llm_request = LLMRequest(
                messages=messages,
                model=self.config.model,
                temperature=0.3,  # Lower temperature for analysis
                max_tokens=1024
            )
            
            response = await self.llm_manager.complete_async(llm_request)
            
            # Parse observation
            try:
                response_text = response.content if hasattr(response, 'content') else str(response)
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    observation = json.loads(json_match.group())
                else:
                    observation = {
                        "observation": response_text,
                        "sufficient": True,
                        "continue": False
                    }
            except json.JSONDecodeError:
                observation = {
                    "observation": "Tool execution completed",
                    "sufficient": True,
                    "continue": False
                }
                
            return observation
            
        except Exception as e:
            logger.error(f"Observation failed: {str(e)}")
            return {
                "observation": "Error during observation",
                "sufficient": False,
                "continue": False,
                "error": str(e)
            }
            
    async def process_image(self, image_data: Union[str, bytes], query: str) -> str:
        """
        Process an image with a query.
        
        Args:
            image_data: Base64 encoded image or raw bytes
            query: Question about the image
            
        Returns:
            Response about the image
        """
        logger.info("Processing image with query")
        
        # Convert to base64 if needed
        if isinstance(image_data, bytes):
            image_b64 = base64.b64encode(image_data).decode('utf-8')
        else:
            image_b64 = image_data
            
        # Build multimodal message
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": query},
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/jpeg",
                            "data": image_b64
                        }
                    }
                ]
            }
        ]
        
        # Call LLM with image
        from llm.base_provider import LLMRequest
        
        llm_request = LLMRequest(
            messages=messages,
            model=self.config.model,
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens
        )
        
        response = await self.llm_manager.complete_async(llm_request)
        
        return response.content if hasattr(response, 'content') else "Unable to process image"
        
    async def process_document(self, file_path: Path, query: Optional[str] = None) -> str:
        """
        Process a document and optionally answer a query about it.
        
        Args:
            file_path: Path to the document
            query: Optional question about the document
            
        Returns:
            Document summary or query response
        """
        logger.info(f"Processing document: {file_path}")
        
        if not self.ingestion_manager:
            return "Document ingestion not configured"
            
        # Ingest document
        try:
            result = await self.ingestion_manager.ingest_document(str(file_path))
            
            if not query:
                return f"Document processed: {result.get('chunks', 0)} chunks created"
                
            # If there's a query, search for relevant chunks
            if self.vector_store:
                search_results = self.vector_store.search(query, n_results=5)
                
                # Build context from search results
                context = "\n\nRelevant document sections:\n"
                if search_results and search_results.get("documents"):
                    for docs in search_results["documents"]:
                        for doc in docs:
                            context += f"{doc}\n---\n"
                            
                # Answer query with context
                messages = [
                    {"role": "system", "content": "Answer based on the document context provided."},
                    {"role": "user", "content": f"Document context:\n{context}\n\nQuestion: {query}"}
                ]
                
                from llm.base_provider import LLMRequest
                
                llm_request = LLMRequest(
                    messages=messages,
                    model=self.config.model,
                    temperature=self.config.temperature,
                    max_tokens=self.config.max_tokens
                )
                
                response = await self.llm_manager.complete_async(llm_request)
                
                return response.content if hasattr(response, 'content') else "Unable to answer query"
                
            return "Document processed but vector store not available for search"
            
        except Exception as e:
            logger.error(f"Document processing failed: {str(e)}")
            return f"Error processing document: {str(e)}"
            
    async def process_message(self, message: str) -> Dict[str, Any]:
        """
        Process a message from WebSocket and return formatted response.
        This method bridges the Socket.io handlers with the agent's run() method.
        
        Args:
            message: User message content
            
        Returns:
            Formatted response dict with content for WebSocket
        """
        logger.info(f"Processing WebSocket message: {message[:100]}...")
        
        try:
            # Use the existing run method to process the message
            result = await self.run(message)
            
            # Extract the final response from the result
            if isinstance(result, dict):
                # Get the response content from the result
                content = result.get("response", str(result))
            else:
                content = str(result)
            
            # Return formatted response for Socket.io
            response = {
                "content": content,
                "status": "success",
                "agent_id": self.config.name,
                "timestamp": __import__('time').time()
            }
            
            logger.info("Message processed successfully")
            return response
            
        except Exception as e:
            logger.error(f"Error processing message: {str(e)}")
            
            # Return error response
            return {
                "content": f"I encountered an error processing your message: {str(e)}",
                "status": "error",
                "agent_id": self.config.name,
                "timestamp": __import__('time').time(),
                "error": str(e)
            }

    async def save_to_memory(self, content: str, user_id: str = "default") -> bool:
        """
        Save information to long-term memory.
        
        Args:
            content: Content to save
            user_id: User identifier
            
        Returns:
            Success status
        """
        if not self.config.enable_memory or not self.memory_manager:
            return False
            
        try:
            await self.memory_manager.add_memory(
                content=content,
                user_id=user_id,
                metadata={"agent": self.config.name}
            )
            logger.info("Saved to memory")
            return True
        except Exception as e:
            logger.error(f"Memory save failed: {str(e)}")
            return False
