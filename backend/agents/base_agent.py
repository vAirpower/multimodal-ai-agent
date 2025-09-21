"""
Base Agent Abstract Class

Defines the interface for all agent implementations in the system.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, AsyncGenerator, Union
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import logging
from datetime import datetime


logger = logging.getLogger(__name__)


class AgentState(Enum):
    """Agent execution states."""
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    OBSERVING = "observing"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class AgentMessage:
    """Represents a message in the agent conversation."""
    role: str  # 'user', 'assistant', 'system', 'tool'
    content: str
    timestamp: datetime = field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = field(default_factory=dict)
    tool_calls: Optional[List[Dict]] = None
    tool_results: Optional[List[Dict]] = None


@dataclass
class AgentResponse:
    """Response from agent execution."""
    content: str
    state: AgentState
    messages: List[AgentMessage]
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    usage: Optional[Dict[str, int]] = None


@dataclass
class AgentConfig:
    """Configuration for agent behavior."""
    name: str = "MultimodalAgent"
    description: str = "A multimodal AI assistant"
    model: str = "claude-3-5-sonnet"
    temperature: float = 0.7
    max_tokens: int = 4096
    max_iterations: int = 10
    enable_streaming: bool = True
    enable_memory: bool = True
    enable_tools: bool = True
    verbose: bool = False
    system_prompt: Optional[str] = None
    tool_config: Dict[str, Any] = field(default_factory=dict)


class BaseAgent(ABC):
    """Abstract base class for all agents."""
    
    def __init__(self, config: Optional[AgentConfig] = None):
        """
        Initialize the agent.
        
        Args:
            config: Agent configuration
        """
        self.config = config or AgentConfig()
        self.state = AgentState.IDLE
        self.conversation_history: List[AgentMessage] = []
        self.context: Dict[str, Any] = {}
        self.tools: Dict[str, Any] = {}
        self._initialize()
        
    def _initialize(self):
        """Initialize agent components."""
        logger.info(f"Initializing {self.config.name}")
        
    @abstractmethod
    async def think(self, query: str, context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Process and understand the user query.
        
        Args:
            query: User input/query
            context: Additional context for processing
            
        Returns:
            Thought process and plan
        """
        pass
    
    @abstractmethod
    async def act(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute actions based on the thought/plan.
        
        Args:
            plan: The plan from the think phase
            
        Returns:
            Action results
        """
        pass
    
    @abstractmethod
    async def observe(self, action_results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Observe and evaluate action results.
        
        Args:
            action_results: Results from action execution
            
        Returns:
            Observations and next steps
        """
        pass
    
    async def execute(self, query: str, context: Optional[Dict] = None, **kwargs) -> Dict[str, Any]:
        """
        Execute the complete ReAct loop.
        
        Args:
            query: User query
            context: Optional context
            **kwargs: Additional arguments
            
        Returns:
            Final execution results
        """
        # Default implementation of ReAct loop
        thought = await self.think(query, context)
        action = await self.act(thought)
        observation = await self.observe(action)
        
        return {
            'thought': thought,
            'action': action,
            'observation': observation,
            'final_answer': observation.get('result', action.get('result'))
        }
        
    async def run(
        self, 
        query: str, 
        context: Optional[Dict] = None,
        stream: bool = False
    ) -> Union[AgentResponse, AsyncGenerator[AgentResponse, None]]:
        """
        Main execution loop for the agent (ReAct pattern).
        
        Args:
            query: User input/query
            context: Additional context
            stream: Whether to stream responses
            
        Returns:
            Agent response or async generator for streaming
        """
        if stream and self.config.enable_streaming:
            return self._run_stream(query, context)
        else:
            return await self._run_sync(query, context)
            
    async def _run_sync(self, query: str, context: Optional[Dict] = None) -> AgentResponse:
        """
        Synchronous execution of agent.
        
        Args:
            query: User input
            context: Additional context
            
        Returns:
            Complete agent response
        """
        try:
            self.state = AgentState.THINKING
            
            # Add user message to history
            user_msg = AgentMessage(
                role="user",
                content=query,
                metadata={"context": context}
            )
            self.conversation_history.append(user_msg)
            
            # ReAct loop
            iterations = 0
            final_response = ""
            
            while iterations < self.config.max_iterations:
                # Think
                thought = await self.think(query, context)
                
                # Check if complete
                if thought.get("complete", False):
                    final_response = thought.get("response", "")
                    self.state = AgentState.COMPLETE
                    break
                    
                # Act
                self.state = AgentState.ACTING
                action_results = await self.act(thought)
                
                # Observe
                self.state = AgentState.OBSERVING
                observation = await self.observe(action_results)
                
                # Update context for next iteration
                context = {
                    **(context or {}),
                    "previous_thought": thought,
                    "previous_action": action_results,
                    "observation": observation
                }
                
                iterations += 1
                
            # Create assistant message
            assistant_msg = AgentMessage(
                role="assistant",
                content=final_response,
                metadata={"iterations": iterations}
            )
            self.conversation_history.append(assistant_msg)
            
            return AgentResponse(
                content=final_response,
                state=self.state,
                messages=self.conversation_history[-2:],  # Return last exchange
                metadata={"iterations": iterations}
            )
            
        except Exception as e:
            logger.error(f"Agent execution error: {str(e)}")
            self.state = AgentState.ERROR
            return AgentResponse(
                content="I encountered an error while processing your request.",
                state=self.state,
                messages=self.conversation_history,
                error=str(e)
            )
            
    async def _run_stream(
        self, 
        query: str, 
        context: Optional[Dict] = None
    ) -> AsyncGenerator[AgentResponse, None]:
        """
        Streaming execution of agent.
        
        Args:
            query: User input
            context: Additional context
            
        Yields:
            Incremental agent responses
        """
        try:
            self.state = AgentState.THINKING
            
            # Add user message
            user_msg = AgentMessage(
                role="user",
                content=query,
                metadata={"context": context}
            )
            self.conversation_history.append(user_msg)
            
            # Stream thinking process
            yield AgentResponse(
                content="Thinking...",
                state=self.state,
                messages=[user_msg],
                metadata={"streaming": True}
            )
            
            # Execute ReAct loop with streaming
            iterations = 0
            accumulated_response = ""
            
            while iterations < self.config.max_iterations:
                # Think
                thought = await self.think(query, context)
                
                # Stream thought
                if self.config.verbose:
                    yield AgentResponse(
                        content=f"Thought: {thought.get('reasoning', '')}",
                        state=AgentState.THINKING,
                        messages=[],
                        metadata={"iteration": iterations}
                    )
                
                # Check if complete
                if thought.get("complete", False):
                    response_chunk = thought.get("response", "")
                    accumulated_response += response_chunk
                    
                    yield AgentResponse(
                        content=response_chunk,
                        state=AgentState.COMPLETE,
                        messages=[],
                        metadata={"final": True}
                    )
                    break
                    
                # Act
                self.state = AgentState.ACTING
                action_results = await self.act(thought)
                
                # Stream action
                if self.config.verbose:
                    yield AgentResponse(
                        content=f"Action: {action_results.get('action', '')}",
                        state=self.state,
                        messages=[],
                        metadata={"iteration": iterations}
                    )
                
                # Observe
                self.state = AgentState.OBSERVING
                observation = await self.observe(action_results)
                
                # Stream observation
                if self.config.verbose:
                    yield AgentResponse(
                        content=f"Observation: {observation.get('result', '')}",
                        state=self.state,
                        messages=[],
                        metadata={"iteration": iterations}
                    )
                
                # Update context
                context = {
                    **(context or {}),
                    "previous_thought": thought,
                    "previous_action": action_results,
                    "observation": observation
                }
                
                iterations += 1
                
            # Final message
            assistant_msg = AgentMessage(
                role="assistant",
                content=accumulated_response,
                metadata={"iterations": iterations}
            )
            self.conversation_history.append(assistant_msg)
            
        except Exception as e:
            logger.error(f"Streaming error: {str(e)}")
            self.state = AgentState.ERROR
            yield AgentResponse(
                content=f"Error: {str(e)}",
                state=self.state,
                messages=self.conversation_history,
                error=str(e)
            )
            
    def register_tool(self, name: str, tool: Any) -> None:
        """
        Register a tool for the agent to use.
        
        Args:
            name: Tool name
            tool: Tool implementation
        """
        self.tools[name] = tool
        logger.info(f"Registered tool: {name}")
        
    def clear_history(self) -> None:
        """Clear conversation history."""
        self.conversation_history = []
        logger.info("Conversation history cleared")
        
    def get_state(self) -> Dict[str, Any]:
        """
        Get current agent state.
        
        Returns:
            Current state dictionary
        """
        return {
            "state": self.state.value,
            "config": self.config.__dict__,
            "history_length": len(self.conversation_history),
            "context": self.context,
            "tools": list(self.tools.keys())
        }
        
    def set_state(self, state: Dict[str, Any]) -> None:
        """
        Set agent state.
        
        Args:
            state: State dictionary
        """
        if "state" in state:
            self.state = AgentState(state["state"])
        if "context" in state:
            self.context = state["context"]
        logger.info("Agent state updated")
