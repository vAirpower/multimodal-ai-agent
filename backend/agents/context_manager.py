"""
Context Manager

Manages conversation context, token limits, and context window optimization.
"""

import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import tiktoken


logger = logging.getLogger(__name__)


@dataclass
class ContextWindow:
    """Represents a context window with token tracking."""
    max_tokens: int = 128000  # Default for Claude 3
    used_tokens: int = 0
    messages: List[Dict[str, Any]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    @property
    def available_tokens(self) -> int:
        """Get available tokens in the window."""
        return self.max_tokens - self.used_tokens
        
    @property
    def usage_percentage(self) -> float:
        """Get context usage percentage."""
        return (self.used_tokens / self.max_tokens) * 100 if self.max_tokens > 0 else 0


class ContextManager:
    """Manages context for agent conversations."""
    
    # Model context limits
    MODEL_LIMITS = {
        "claude-3-5-sonnet": 200000,
        "claude-3-opus": 200000,
        "claude-3-sonnet": 200000,
        "claude-3-haiku": 200000,
        "gpt-4-turbo": 128000,
        "gpt-4": 8192,
        "gpt-3.5-turbo": 16384,
        "gpt-4o": 128000,
        "gpt-4o-mini": 128000,
    }
    
    def __init__(self, model: str = "claude-3-5-sonnet", reserve_tokens: int = 4096):
        """
        Initialize the context manager.
        
        Args:
            model: Model name for context limits
            reserve_tokens: Tokens to reserve for response
        """
        self.model = model
        self.reserve_tokens = reserve_tokens
        
        # Set max tokens based on model
        max_tokens = self.MODEL_LIMITS.get(model, 128000)
        self.context_window = ContextWindow(
            max_tokens=max_tokens - reserve_tokens
        )
        
        # Initialize tokenizer (using GPT tokenizer as approximation)
        try:
            self.tokenizer = tiktoken.get_encoding("cl100k_base")
        except:
            logger.warning("Tokenizer not available, using approximation")
            self.tokenizer = None
            
        logger.info(f"Context manager initialized for {model} with {max_tokens} tokens")
        
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in a text string.
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Number of tokens
        """
        if self.tokenizer:
            try:
                return len(self.tokenizer.encode(text))
            except Exception as e:
                logger.warning(f"Tokenizer error: {e}, using approximation")
                
        # Fallback: approximate 4 characters per token
        return len(text) // 4
        
    def count_message_tokens(self, message: Dict[str, Any]) -> int:
        """
        Count tokens in a message.
        
        Args:
            message: Message dictionary
            
        Returns:
            Number of tokens
        """
        # Count role and content
        tokens = self.count_tokens(message.get("role", ""))
        
        content = message.get("content", "")
        if isinstance(content, str):
            tokens += self.count_tokens(content)
        elif isinstance(content, list):
            # Handle multimodal content
            for item in content:
                if isinstance(item, dict):
                    if item.get("type") == "text":
                        tokens += self.count_tokens(item.get("text", ""))
                    elif item.get("type") == "image":
                        # Approximate tokens for image
                        tokens += 765  # Base64 encoded image approximation
                        
        # Add overhead for message structure
        tokens += 4  # Approximate overhead
        
        return tokens
        
    def add_message(self, message: Dict[str, Any]) -> bool:
        """
        Add a message to the context.
        
        Args:
            message: Message to add
            
        Returns:
            True if added successfully, False if would exceed limit
        """
        tokens = self.count_message_tokens(message)
        
        if self.context_window.used_tokens + tokens > self.context_window.max_tokens:
            logger.warning(f"Message would exceed context limit ({tokens} tokens)")
            return False
            
        self.context_window.messages.append(message)
        self.context_window.used_tokens += tokens
        
        logger.debug(f"Added message ({tokens} tokens), total: {self.context_window.used_tokens}")
        return True
        
    def get_messages(self, max_messages: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Get messages from context.
        
        Args:
            max_messages: Maximum number of messages to return
            
        Returns:
            List of messages
        """
        if max_messages:
            return self.context_window.messages[-max_messages:]
        return self.context_window.messages
        
    def compress_context(self, target_ratio: float = 0.7) -> List[Dict[str, Any]]:
        """
        Compress context to target ratio of max tokens.
        
        Args:
            target_ratio: Target usage ratio (0.0 to 1.0)
            
        Returns:
            Compressed messages
        """
        target_tokens = int(self.context_window.max_tokens * target_ratio)
        
        if self.context_window.used_tokens <= target_tokens:
            return self.context_window.messages
            
        logger.info(f"Compressing context from {self.context_window.used_tokens} to {target_tokens} tokens")
        
        # Strategy 1: Remove old messages (keep system and recent)
        compressed_messages = []
        compressed_tokens = 0
        
        # Always keep system messages
        for msg in self.context_window.messages:
            if msg.get("role") == "system":
                compressed_messages.append(msg)
                compressed_tokens += self.count_message_tokens(msg)
                
        # Add recent messages up to limit
        for msg in reversed(self.context_window.messages):
            if msg.get("role") != "system":
                msg_tokens = self.count_message_tokens(msg)
                if compressed_tokens + msg_tokens <= target_tokens:
                    compressed_messages.insert(1, msg)  # Insert after system messages
                    compressed_tokens += msg_tokens
                else:
                    break
                    
        self.context_window.messages = compressed_messages
        self.context_window.used_tokens = compressed_tokens
        
        logger.info(f"Context compressed to {compressed_tokens} tokens")
        return compressed_messages
        
    def summarize_context(self, llm_callback) -> str:
        """
        Summarize the conversation context.
        
        Args:
            llm_callback: Async function to call LLM for summarization
            
        Returns:
            Summary of the conversation
        """
        # Build conversation text
        conversation_text = "\n".join([
            f"{msg.get('role', 'unknown')}: {msg.get('content', '')[:500]}"
            for msg in self.context_window.messages
        ])
        
        summary_prompt = f"""Summarize the following conversation concisely:

{conversation_text}

Focus on:
- Key topics discussed
- Important decisions or conclusions
- Relevant context for future interactions

Summary:"""
        
        # This would need to be called asynchronously in practice
        return summary_prompt
        
    def extract_key_information(self) -> Dict[str, Any]:
        """
        Extract key information from the context.
        
        Returns:
            Dictionary of extracted information
        """
        key_info = {
            "topics": [],
            "entities": [],
            "decisions": [],
            "questions": [],
            "facts": []
        }
        
        for message in self.context_window.messages:
            content = message.get("content", "")
            if isinstance(content, str):
                # Simple extraction (would use NLP in production)
                if "?" in content:
                    key_info["questions"].append(content[:100])
                    
                # Extract potential topics (words with capital letters)
                import re
                topics = re.findall(r'\b[A-Z][a-z]+\b', content)
                key_info["topics"].extend(topics[:5])
                
        # Deduplicate
        key_info["topics"] = list(set(key_info["topics"]))
        
        return key_info
        
    def create_context_snapshot(self) -> Dict[str, Any]:
        """
        Create a snapshot of the current context state.
        
        Returns:
            Context snapshot
        """
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "model": self.model,
            "window_stats": {
                "max_tokens": self.context_window.max_tokens,
                "used_tokens": self.context_window.used_tokens,
                "available_tokens": self.context_window.available_tokens,
                "usage_percentage": self.context_window.usage_percentage,
                "message_count": len(self.context_window.messages)
            },
            "key_information": self.extract_key_information(),
            "metadata": self.context_window.metadata
        }
        
    def restore_from_snapshot(self, snapshot: Dict[str, Any]):
        """
        Restore context from a snapshot.
        
        Args:
            snapshot: Context snapshot to restore
        """
        # Restore metadata
        self.context_window.metadata = snapshot.get("metadata", {})
        
        # Note: Messages would need to be restored separately
        logger.info("Context restored from snapshot")
        
    def get_context_for_prompt(
        self, 
        system_prompt: str,
        user_query: str,
        include_history: bool = True,
        max_history: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Prepare context for an LLM prompt.
        
        Args:
            system_prompt: System prompt to use
            user_query: Current user query
            include_history: Whether to include conversation history
            max_history: Maximum history messages to include
            
        Returns:
            List of messages ready for LLM
        """
        messages = []
        
        # Add system prompt
        messages.append({
            "role": "system",
            "content": system_prompt
        })
        
        # Add conversation history if requested
        if include_history and self.context_window.messages:
            # Get recent history
            history_messages = self.get_messages(max_messages=max_history)
            
            # Filter out system messages (we already have one)
            history_messages = [
                msg for msg in history_messages 
                if msg.get("role") != "system"
            ]
            
            messages.extend(history_messages)
            
        # Add current query
        messages.append({
            "role": "user",
            "content": user_query
        })
        
        return messages
        
    def optimize_for_model(self, model: str):
        """
        Optimize context for a specific model.
        
        Args:
            model: Model name
        """
        if model != self.model:
            logger.info(f"Switching context optimization from {self.model} to {model}")
            self.model = model
            
            # Update token limits
            max_tokens = self.MODEL_LIMITS.get(model, 128000)
            self.context_window.max_tokens = max_tokens - self.reserve_tokens
            
            # Compress if needed
            if self.context_window.used_tokens > self.context_window.max_tokens:
                self.compress_context()
                
    def clear(self):
        """Clear all context."""
        self.context_window.messages.clear()
        self.context_window.used_tokens = 0
        self.context_window.metadata.clear()
        logger.info("Context cleared")
        
    def get_statistics(self) -> Dict[str, Any]:
        """
        Get context statistics.
        
        Returns:
            Dictionary of statistics
        """
        message_types = {}
        for msg in self.context_window.messages:
            role = msg.get("role", "unknown")
            message_types[role] = message_types.get(role, 0) + 1
            
        return {
            "total_messages": len(self.context_window.messages),
            "message_types": message_types,
            "total_tokens": self.context_window.used_tokens,
            "max_tokens": self.context_window.max_tokens,
            "available_tokens": self.context_window.available_tokens,
            "usage_percentage": f"{self.context_window.usage_percentage:.1f}%",
            "model": self.model,
            "reserve_tokens": self.reserve_tokens
        }
