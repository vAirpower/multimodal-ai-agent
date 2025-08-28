"""
LLM Provider Package

This package provides a unified interface for multiple Large Language Model providers,
enabling hot-swappable model selection and fallback chains for reliability.

Key Components:
- BaseProvider: Abstract base class for all LLM providers
- AnthropicProvider: Claude model integration
- OpenAIProvider: GPT model integration
- LLMProviderManager: Manages multiple providers with fallback support

Example Usage:
    from backend.llm import LLMProviderManager, AnthropicProvider, OpenAIProvider
    
    # Initialize manager
    manager = LLMProviderManager()
    
    # Register providers
    manager.register_provider("anthropic", AnthropicProvider())
    manager.register_provider("openai", OpenAIProvider())
    
    # Set primary provider
    manager.set_primary_provider("anthropic")
    
    # Make a completion request
    response = await manager.complete_with_primary(
        messages=[{"role": "user", "content": "Hello!"}],
        model="claude-3-opus-20240229"
    )
"""

# Base classes and data models
from .base_provider import (
    BaseProvider,
    ModelCapability,
    ModelInfo,
    LLMRequest,
    LLMResponse,
    LLMMessage,
    LLMError,
    LLMProviderError
)

# Provider implementations
from .anthropic_provider import AnthropicProvider
from .openai_provider import OpenAIProvider

# Manager for handling multiple providers
from .provider_manager import LLMProviderManager

# Version information
__version__ = "0.1.0"

# Expose key classes at package level
__all__ = [
    # Base classes
    "BaseProvider",
    "ModelCapability",
    "ModelInfo",
    "LLMRequest",
    "LLMResponse",
    "LLMMessage",
    "LLMError",
    "LLMProviderError",
    
    # Providers
    "AnthropicProvider",
    "OpenAIProvider",
    
    # Manager
    "LLMProviderManager",
]

# Default configuration
DEFAULT_PROVIDERS = {
    "anthropic": {
        "class": AnthropicProvider,
        "models": [
            "claude-3-opus-20240229",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307",
            "claude-3-5-sonnet-20241022"
        ],
        "default_model": "claude-3-5-sonnet-20241022"
    },
    "openai": {
        "class": OpenAIProvider,
        "models": [
            "gpt-4o",
            "gpt-4o-mini",
            "gpt-4-turbo",
            "gpt-3.5-turbo"
        ],
        "default_model": "gpt-4o"
    }
}

def create_default_manager() -> LLMProviderManager:
    """
    Create a pre-configured LLM provider manager with default providers.
    
    Returns:
        LLMProviderManager: Manager with registered default providers
    
    Note:
        This requires API keys to be set in environment variables:
        - ANTHROPIC_API_KEY for Anthropic/Claude
        - OPENAI_API_KEY for OpenAI/GPT
    """
    import os
    
    manager = LLMProviderManager()
    
    # Register Anthropic if API key is available
    if os.getenv("ANTHROPIC_API_KEY"):
        try:
            provider = AnthropicProvider(api_key=os.getenv("ANTHROPIC_API_KEY"))
            manager.register_provider("anthropic", provider)
        except Exception as e:
            print(f"Warning: Could not initialize Anthropic provider: {e}")
    
    # Register OpenAI if API key is available
    if os.getenv("OPENAI_API_KEY"):
        try:
            provider = OpenAIProvider(api_key=os.getenv("OPENAI_API_KEY"))
            manager.register_provider("openai", provider)
        except Exception as e:
            print(f"Warning: Could not initialize OpenAI provider: {e}")
    
    # Set primary provider based on availability
    if "anthropic" in manager.providers:
        manager.set_primary_provider("anthropic")
    elif "openai" in manager.providers:
        manager.set_primary_provider("openai")
    
    return manager

# Utility function for quick model info lookup
def get_model_info(provider_name: str, model_name: str) -> ModelInfo:
    """
    Get model information for a specific provider and model.
    
    Args:
        provider_name: Name of the provider (anthropic, openai)
        model_name: Name of the model
        
    Returns:
        ModelInfo: Model information object
        
    Raises:
        ValueError: If provider or model not found
    """
    if provider_name not in DEFAULT_PROVIDERS:
        raise ValueError(f"Unknown provider: {provider_name}")
    
    provider_config = DEFAULT_PROVIDERS[provider_name]
    if model_name not in provider_config["models"]:
        raise ValueError(f"Unknown model {model_name} for provider {provider_name}")
    
    # Create temporary provider instance to get model info
    provider_class = provider_config["class"]
    temp_provider = provider_class(api_key="dummy")  # API key not needed for model info
    
    return temp_provider.get_model_info(model_name)
