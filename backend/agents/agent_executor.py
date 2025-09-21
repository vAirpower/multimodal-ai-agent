"""
Agent Executor

Implements the ReAct (Reasoning and Acting) execution pattern for agents.
"""

import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, AsyncGenerator
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from .base_agent import AgentState, AgentMessage, AgentResponse
from .context_manager import ContextManager
from .prompt_manager import PromptManager


logger = logging.getLogger(__name__)


class ExecutionMode(Enum):
    """Execution modes for the agent."""
    REACT = "react"  # Reasoning and Acting loop
    DIRECT = "direct"  # Direct response without loop
    TOOL_ONLY = "tool_only"  # Only execute tools
    CHAT = "chat"  # Conversational mode


@dataclass
class ExecutionStep:
    """Represents a single step in the execution."""
    step_number: int
    phase: str  # 'think', 'act', 'observe'
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.utcnow)
    duration_ms: Optional[int] = None
    error: Optional[str] = None


@dataclass
class ExecutionTrace:
    """Trace of the entire execution."""
    execution_id: str
    mode: ExecutionMode
    steps: List[ExecutionStep] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.utcnow)
    end_time: Optional[datetime] = None
    total_tokens: int = 0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def duration_ms(self) -> Optional[int]:
        """Get total execution duration in milliseconds."""
        if self.end_time:
            delta = self.end_time - self.start_time
            return int(delta.total_seconds() * 1000)
        return None


class AgentExecutor:
    """
    Executes agent logic following the ReAct pattern.
    
    The ReAct pattern alternates between:
    1. Thinking: Reasoning about the problem
    2. Acting: Taking actions (tool use, API calls, etc.)
    3. Observing: Analyzing results and determining next steps
    """
    
    def __init__(
        self,
        agent,
        context_manager: Optional[ContextManager] = None,
        prompt_manager: Optional[PromptManager] = None,
        max_iterations: int = 10,
        mode: ExecutionMode = ExecutionMode.REACT
    ):
        """
        Initialize the executor.
        
        Args:
            agent: The agent to execute
            context_manager: Context manager for conversation
            prompt_manager: Prompt manager for templates
            max_iterations: Maximum iterations for ReAct loop
            mode: Execution mode
        """
        self.agent = agent
        self.context_manager = context_manager or ContextManager()
        self.prompt_manager = prompt_manager or PromptManager()
        self.max_iterations = max_iterations
        self.mode = mode
        self.current_trace: Optional[ExecutionTrace] = None
        
        logger.info(f"Agent executor initialized in {mode.value} mode")
        
    async def execute(
        self,
        query: str,
        context: Optional[Dict[str, Any]] = None,
        stream: bool = False
    ) -> AgentResponse:
        """
        Main execution entry point.
        
        Args:
            query: User query
            context: Additional context
            stream: Whether to stream responses
            
        Returns:
            Agent response
        """
        # Create execution trace
        import uuid
        self.current_trace = ExecutionTrace(
            execution_id=str(uuid.uuid4()),
            mode=self.mode,
            metadata={"query": query, "context": context}
        )
        
        try:
            # Route based on execution mode
            if self.mode == ExecutionMode.REACT:
                response = await self._execute_react(query, context, stream)
            elif self.mode == ExecutionMode.DIRECT:
                response = await self._execute_direct(query, context)
            elif self.mode == ExecutionMode.TOOL_ONLY:
                response = await self._execute_tools(query, context)
            elif self.mode == ExecutionMode.CHAT:
                response = await self._execute_chat(query, context)
            else:
                raise ValueError(f"Unknown execution mode: {self.mode}")
                
            # Finalize trace
            self.current_trace.end_time = datetime.utcnow()
            
            # Add trace to response metadata
            response.metadata["execution_trace"] = self._serialize_trace()
            
            return response
            
        except Exception as e:
            logger.error(f"Execution failed: {str(e)}")
            return AgentResponse(
                content=f"Execution failed: {str(e)}",
                state=AgentState.ERROR,
                messages=[],
                error=str(e)
            )
            
    async def _execute_react(
        self,
        query: str,
        context: Optional[Dict[str, Any]],
        stream: bool
    ) -> AgentResponse:
        """
        Execute using ReAct pattern.
        
        Args:
            query: User query
            context: Additional context
            stream: Whether to stream
            
        Returns:
            Agent response
        """
        logger.info("Executing ReAct pattern")
        
        # Initialize
        iteration = 0
        final_response = ""
        accumulated_context = context or {}
        
        # Add to context manager
        self.context_manager.add_message({
            "role": "user",
            "content": query
        })
        
        while iteration < self.max_iterations:
            iteration += 1
            logger.debug(f"ReAct iteration {iteration}")
            
            # THINK phase
            think_step = await self._think_step(query, accumulated_context, iteration)
            
            # Check if complete
            if think_step.output_data.get("complete", False):
                final_response = think_step.output_data.get("response", "")
                break
                
            # ACT phase
            if think_step.output_data.get("needs_tools", False):
                act_step = await self._act_step(think_step.output_data, iteration)
                
                # OBSERVE phase
                observe_step = await self._observe_step(act_step.output_data, iteration)
                
                # Update context with observations
                accumulated_context.update({
                    "previous_thought": think_step.output_data,
                    "previous_action": act_step.output_data,
                    "observation": observe_step.output_data
                })
                
                # Check if we should continue
                if not observe_step.output_data.get("continue", True):
                    final_response = observe_step.output_data.get("summary", "Task completed")
                    break
            else:
                # No tools needed, generate response
                final_response = think_step.output_data.get("response", "")
                break
                
        # Add final response to context
        self.context_manager.add_message({
            "role": "assistant",
            "content": final_response
        })
        
        return AgentResponse(
            content=final_response,
            state=AgentState.COMPLETE,
            messages=self.context_manager.get_messages(max_messages=2),
            metadata={"iterations": iteration}
        )
        
    async def _think_step(
        self,
        query: str,
        context: Dict[str, Any],
        step_number: int
    ) -> ExecutionStep:
        """
        Execute thinking phase.
        
        Args:
            query: User query
            context: Current context
            step_number: Step number
            
        Returns:
            Execution step with thinking results
        """
        start_time = datetime.utcnow()
        
        try:
            # Use agent's think method
            thought = await self.agent.think(query, context)
            
            step = ExecutionStep(
                step_number=step_number,
                phase="think",
                input_data={"query": query, "context": context},
                output_data=thought
            )
            
        except Exception as e:
            logger.error(f"Think step failed: {str(e)}")
            step = ExecutionStep(
                step_number=step_number,
                phase="think",
                input_data={"query": query},
                output_data={"error": str(e)},
                error=str(e)
            )
            
        # Calculate duration
        step.duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Add to trace
        if self.current_trace:
            self.current_trace.steps.append(step)
            
        return step
        
    async def _act_step(
        self,
        plan: Dict[str, Any],
        step_number: int
    ) -> ExecutionStep:
        """
        Execute acting phase.
        
        Args:
            plan: Action plan from thinking
            step_number: Step number
            
        Returns:
            Execution step with action results
        """
        start_time = datetime.utcnow()
        
        try:
            # Use agent's act method
            action_results = await self.agent.act(plan)
            
            step = ExecutionStep(
                step_number=step_number,
                phase="act",
                input_data=plan,
                output_data=action_results
            )
            
        except Exception as e:
            logger.error(f"Act step failed: {str(e)}")
            step = ExecutionStep(
                step_number=step_number,
                phase="act",
                input_data=plan,
                output_data={"error": str(e)},
                error=str(e)
            )
            
        # Calculate duration
        step.duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Add to trace
        if self.current_trace:
            self.current_trace.steps.append(step)
            
        return step
        
    async def _observe_step(
        self,
        action_results: Dict[str, Any],
        step_number: int
    ) -> ExecutionStep:
        """
        Execute observation phase.
        
        Args:
            action_results: Results from action
            step_number: Step number
            
        Returns:
            Execution step with observations
        """
        start_time = datetime.utcnow()
        
        try:
            # Use agent's observe method
            observation = await self.agent.observe(action_results)
            
            step = ExecutionStep(
                step_number=step_number,
                phase="observe",
                input_data=action_results,
                output_data=observation
            )
            
        except Exception as e:
            logger.error(f"Observe step failed: {str(e)}")
            step = ExecutionStep(
                step_number=step_number,
                phase="observe",
                input_data=action_results,
                output_data={"error": str(e)},
                error=str(e)
            )
            
        # Calculate duration
        step.duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Add to trace
        if self.current_trace:
            self.current_trace.steps.append(step)
            
        return step
        
    async def _execute_direct(
        self,
        query: str,
        context: Optional[Dict[str, Any]]
    ) -> AgentResponse:
        """
        Execute direct response without ReAct loop.
        
        Args:
            query: User query
            context: Additional context
            
        Returns:
            Agent response
        """
        logger.info("Executing direct mode")
        
        # Single thinking step
        thought = await self.agent.think(query, context)
        
        # Generate response
        response = thought.get("response", "")
        
        return AgentResponse(
            content=response,
            state=AgentState.COMPLETE,
            messages=[
                AgentMessage(role="user", content=query),
                AgentMessage(role="assistant", content=response)
            ]
        )
        
    async def _execute_tools(
        self,
        query: str,
        context: Optional[Dict[str, Any]]
    ) -> AgentResponse:
        """
        Execute only tools without reasoning.
        
        Args:
            query: User query
            context: Additional context
            
        Returns:
            Agent response
        """
        logger.info("Executing tool-only mode")
        
        # Parse tool request from query
        tool_request = self._parse_tool_request(query)
        
        # Execute tools
        action_results = await self.agent.act(tool_request)
        
        # Format results
        response = self._format_tool_results(action_results)
        
        return AgentResponse(
            content=response,
            state=AgentState.COMPLETE,
            messages=[
                AgentMessage(role="user", content=query),
                AgentMessage(role="assistant", content=response)
            ]
        )
        
    async def _execute_chat(
        self,
        query: str,
        context: Optional[Dict[str, Any]]
    ) -> AgentResponse:
        """
        Execute in conversational chat mode.
        
        Args:
            query: User query
            context: Additional context
            
        Returns:
            Agent response
        """
        logger.info("Executing chat mode")
        
        # Build conversation context
        messages = self.context_manager.get_context_for_prompt(
            system_prompt=self.agent.config.system_prompt,
            user_query=query
        )
        
        # Get LLM response
        response = await self.agent.llm_manager.generate(
            messages=messages,
            model=self.agent.config.model,
            temperature=self.agent.config.temperature,
            max_tokens=self.agent.config.max_tokens
        )
        
        response_text = response.get("content", "")
        
        # Update context
        self.context_manager.add_message({
            "role": "user",
            "content": query
        })
        self.context_manager.add_message({
            "role": "assistant",
            "content": response_text
        })
        
        return AgentResponse(
            content=response_text,
            state=AgentState.COMPLETE,
            messages=self.context_manager.get_messages(max_messages=2)
        )
        
    def _parse_tool_request(self, query: str) -> Dict[str, Any]:
        """
        Parse tool request from query.
        
        Args:
            query: User query
            
        Returns:
            Tool request dictionary
        """
        # Simple parsing - in production would use NLP
        return {
            "needs_tools": True,
            "tools_to_use": ["search", "calculate"],  # Example
            "parameters": {}
        }
        
    def _format_tool_results(self, results: Dict[str, Any]) -> str:
        """
        Format tool results for display.
        
        Args:
            results: Tool execution results
            
        Returns:
            Formatted string
        """
        formatted = "Tool execution results:\n"
        
        for tool_result in results.get("results", []):
            tool_name = tool_result.get("tool", "unknown")
            result = tool_result.get("result", {})
            formatted += f"\n{tool_name}: {json.dumps(result, indent=2)}\n"
            
        return formatted
        
    def _serialize_trace(self) -> Dict[str, Any]:
        """
        Serialize execution trace for metadata.
        
        Returns:
            Serialized trace
        """
        if not self.current_trace:
            return {}
            
        return {
            "execution_id": self.current_trace.execution_id,
            "mode": self.current_trace.mode.value,
            "duration_ms": self.current_trace.duration_ms,
            "total_steps": len(self.current_trace.steps),
            "steps": [
                {
                    "step": step.step_number,
                    "phase": step.phase,
                    "duration_ms": step.duration_ms,
                    "error": step.error
                }
                for step in self.current_trace.steps
            ]
        }
        
    def get_execution_stats(self) -> Dict[str, Any]:
        """
        Get execution statistics.
        
        Returns:
            Statistics dictionary
        """
        if not self.current_trace:
            return {"error": "No execution trace available"}
            
        think_steps = [s for s in self.current_trace.steps if s.phase == "think"]
        act_steps = [s for s in self.current_trace.steps if s.phase == "act"]
        observe_steps = [s for s in self.current_trace.steps if s.phase == "observe"]
        
        return {
            "execution_id": self.current_trace.execution_id,
            "total_duration_ms": self.current_trace.duration_ms,
            "total_steps": len(self.current_trace.steps),
            "think_steps": len(think_steps),
            "act_steps": len(act_steps),
            "observe_steps": len(observe_steps),
            "errors": len([s for s in self.current_trace.steps if s.error]),
            "mode": self.current_trace.mode.value
        }
