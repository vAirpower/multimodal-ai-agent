"""
Base LLM Provider Interface
Defines the abstract interface that all LLM providers must implement
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, AsyncGenerator, Union
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class LLMProviderError(Exception):
    """Base exception for LLM provider errors"""
    pass


class LLMError(Exception):
    """General LLM error"""
    pass


@dataclass
class LLMMessage:
    """Represents a message in LLM conversation"""
    role: str  # system, user, assistant, function
    content: Union[str, List[Dict[str, Any]]]  # Text or multimodal content
    name: Optional[str] = None  # For function messages
    function_call: Optional[Dict[str, Any]] = None  # For function calls


class ModelCapability(Enum):
    """Capabilities that models might support"""
    CHAT = "chat"
    COMPLETION = "completion"
    VISION = "vision"
    FUNCTION_CALLING = "function_calling"
    STREAMING = "streaming"
    EMBEDDINGS = "embeddings"
    CODE_EXECUTION = "code_execution"


@dataclass
class ModelInfo:
    """Information about a specific model"""
    provider: str
    model_id: str
    display_name: str
    capabilities: List[ModelCapability]
    context_window: int
    max_output_tokens: int
    cost_per_1k_input: float
    cost_per_1k_output: float
    supports_system_message: bool = True
    supports_multiple_images: bool = False
    is_available: bool = True
    description: str = ""


@dataclass
class LLMRequest:
    """Standardized request format for LLM calls"""
    messages: List[Dict[str, Any]]
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: Optional[int] = None
    top_p: Optional[float] = 1.0
    stream: bool = False
    stop_sequences: Optional[List[str]] = None
    system_message: Optional[str] = None
    functions: Optional[List[Dict[str, Any]]] = None
    function_call: Optional[Union[str, Dict[str, str]]] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class LLMResponse:
    """Standardized response format from LLM calls"""
    content: str
    model: str
    provider: str
    usage: Dict[str, int]  # tokens used, cost, etc.
    finish_reason: str
    function_call: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    raw_response: Optional[Any] = None


class BaseProvider(ABC):
    """Abstract base class for LLM providers"""
    
    def __init__(self, api_key: str = None, **kwargs):
        """
        Initialize the provider
        
        Args:
            api_key: API key for the provider
            **kwargs: Additional provider-specific configuration
        """
        self.api_key = api_key
        self.config = kwargs
        self._models_cache = None
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return the name of this provider"""
        pass
    
    @abstractmethod
    def list_models(self) -> List[ModelInfo]:
        """
        List all available models from this provider
        
        Returns:
            List of ModelInfo objects
        """
        pass
    
    @abstractmethod
    def get_model_info(self, model_id: str) -> Optional[ModelInfo]:
        """
        Get information about a specific model
        
        Args:
            model_id: The model identifier
        
        Returns:
            ModelInfo object or None if not found
        """
        pass
    
    @abstractmethod
    def complete(self, request: LLMRequest) -> LLMResponse:
        """
        Synchronous completion request
        
        Args:
            request: Standardized LLM request
        
        Returns:
            Standardized LLM response
        """
        pass
    
    @abstractmethod
    async def complete_async(self, request: LLMRequest) -> LLMResponse:
        """
        Asynchronous completion request
        
        Args:
            request: Standardized LLM request
        
        Returns:
            Standardized LLM response
        """
        pass
    
    @abstractmethod
    async def stream_complete_async(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """
        Streaming completion request
        
        Args:
            request: Standardized LLM request
        
        Yields:
            Chunks of response text
        """
        pass
    
    def validate_request(self, request: LLMRequest) -> bool:
        """
        Validate that a request is properly formatted
        
        Args:
            request: The request to validate
        
        Returns:
            True if valid, raises exception if not
        """
        if not request.messages:
            raise ValueError("Request must include at least one message")
        
        # Validate message format
        for msg in request.messages:
            if 'role' not in msg or 'content' not in msg:
                raise ValueError("Each message must have 'role' and 'content'")
            if msg['role'] not in ['system', 'user', 'assistant', 'function']:
                raise ValueError(f"Invalid role: {msg['role']}")
        
        # Check if model supports requested features
        if request.model:
            model_info = self.get_model_info(request.model)
            if model_info:
                if request.stream and ModelCapability.STREAMING not in model_info.capabilities:
                    raise ValueError(f"Model {request.model} does not support streaming")
                if request.functions and ModelCapability.FUNCTION_CALLING not in model_info.capabilities:
                    raise ValueError(f"Model {request.model} does not support function calling")
        
        return True
    
    def calculate_cost(self, usage: Dict[str, int], model_id: str) -> float:
        """
        Calculate the cost of a request based on token usage
        
        Args:
            usage: Dictionary with 'input_tokens' and 'output_tokens'
            model_id: The model that was used
        
        Returns:
            Total cost in dollars
        """
        model_info = self.get_model_info(model_id)
        if not model_info:
            return 0.0
        
        input_cost = (usage.get('input_tokens', 0) / 1000) * model_info.cost_per_1k_input
        output_cost = (usage.get('output_tokens', 0) / 1000) * model_info.cost_per_1k_output
        
        return input_cost + output_cost
    
    def supports_capability(self, model_id: str, capability: ModelCapability) -> bool:
        """
        Check if a model supports a specific capability
        
        Args:
            model_id: The model to check
            capability: The capability to check for
        
        Returns:
            True if the model supports the capability
        """
        model_info = self.get_model_info(model_id)
        if not model_info:
            return False
        
        return capability in model_info.capabilities
    
    def format_messages_for_provider(self, messages: List[Dict[str, Any]]) -> Any:
        """
        Convert standardized messages to provider-specific format
        Override in subclasses if needed
        
        Args:
            messages: Standardized message list
        
        Returns:
            Provider-specific message format
        """
        return messages
    
    def handle_error(self, error: Exception) -> None:
        """
        Handle provider-specific errors
        Override in subclasses for custom error handling
        
        Args:
            error: The exception that occurred
        """
        logger.error(f"{self.provider_name} error: {str(error)}")
        raise error
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(provider='{self.provider_name}')"
