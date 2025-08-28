"""
LLM Provider Manager
Manages multiple LLM providers and handles model switching
"""

import os
import logging
from typing import Dict, List, Any, Optional, Union, AsyncGenerator
from dataclasses import dataclass
from enum import Enum

from .base_provider import (
    BaseLLMProvider,
    ModelCapability,
    ModelInfo,
    LLMRequest,
    LLMResponse
)
from .anthropic_provider import AnthropicProvider
from .openai_provider import OpenAIProvider

logger = logging.getLogger(__name__)


class ProviderType(Enum):
    """Supported provider types"""
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    BEDROCK = "bedrock"
    OLLAMA = "ollama"
    GROQ = "groq"


@dataclass
class ProviderConfig:
    """Configuration for a provider"""
    provider_type: ProviderType
    api_key: Optional[str] = None
    enabled: bool = True
    default_model: Optional[str] = None
    extra_config: Optional[Dict[str, Any]] = None


class LLMProviderManager:
    """
    Manager for multiple LLM providers
    Handles provider registration, model selection, and request routing
    """
    
    def __init__(self, config: Optional[Dict[str, ProviderConfig]] = None):
        """
        Initialize the provider manager
        
        Args:
            config: Dictionary of provider configurations
        """
        self.providers: Dict[str, BaseLLMProvider] = {}
        self.current_provider: Optional[str] = None
        self.current_model: Optional[str] = None
        self.fallback_chain: List[str] = []
        
        # Initialize providers from config or environment
        if config:
            self._load_from_config(config)
        else:
            self._load_from_environment()
    
    def _load_from_config(self, config: Dict[str, ProviderConfig]):
        """Load providers from configuration"""
        for name, provider_config in config.items():
            if provider_config.enabled:
                try:
                    self.register_provider(
                        name=name,
                        provider_type=provider_config.provider_type,
                        api_key=provider_config.api_key,
                        default_model=provider_config.default_model,
                        **provider_config.extra_config or {}
                    )
                except Exception as e:
                    logger.warning(f"Failed to load provider {name}: {str(e)}")
    
    def _load_from_environment(self):
        """Load providers from environment variables"""
        # Try to load Anthropic
        if os.getenv('ANTHROPIC_API_KEY'):
            try:
                self.register_provider(
                    name='anthropic',
                    provider_type=ProviderType.ANTHROPIC,
                    api_key=os.getenv('ANTHROPIC_API_KEY')
                )
                logger.info("Loaded Anthropic provider from environment")
            except Exception as e:
                logger.warning(f"Failed to load Anthropic provider: {str(e)}")
        
        # Try to load OpenAI
        if os.getenv('OPENAI_API_KEY'):
            try:
                self.register_provider(
                    name='openai',
                    provider_type=ProviderType.OPENAI,
                    api_key=os.getenv('OPENAI_API_KEY')
                )
                logger.info("Loaded OpenAI provider from environment")
            except Exception as e:
                logger.warning(f"Failed to load OpenAI provider: {str(e)}")
        
        # Set default provider
        if self.providers:
            self.current_provider = list(self.providers.keys())[0]
            logger.info(f"Set default provider to: {self.current_provider}")
    
    def register_provider(self, name: str, provider_type: Union[ProviderType, str],
                         api_key: Optional[str] = None, **kwargs) -> BaseLLMProvider:
        """
        Register a new provider
        
        Args:
            name: Name to register the provider under
            provider_type: Type of provider
            api_key: API key for the provider
            **kwargs: Additional provider configuration
        
        Returns:
            The registered provider instance
        """
        if isinstance(provider_type, str):
            provider_type = ProviderType(provider_type)
        
        # Create provider instance based on type
        if provider_type == ProviderType.ANTHROPIC:
            provider = AnthropicProvider(api_key=api_key, **kwargs)
        elif provider_type == ProviderType.OPENAI:
            provider = OpenAIProvider(api_key=api_key, **kwargs)
        else:
            raise ValueError(f"Provider type {provider_type} not yet implemented")
        
        self.providers[name] = provider
        
        # Set as current if it's the first provider
        if not self.current_provider:
            self.current_provider = name
        
        logger.info(f"Registered provider: {name} ({provider_type.value})")
        return provider
    
    def unregister_provider(self, name: str):
        """
        Remove a provider
        
        Args:
            name: Name of the provider to remove
        """
        if name in self.providers:
            del self.providers[name]
            
            # Update current provider if necessary
            if self.current_provider == name:
                self.current_provider = list(self.providers.keys())[0] if self.providers else None
            
            # Remove from fallback chain
            if name in self.fallback_chain:
                self.fallback_chain.remove(name)
            
            logger.info(f"Unregistered provider: {name}")
    
    def list_providers(self) -> List[str]:
        """Get list of registered provider names"""
        return list(self.providers.keys())
    
    def get_provider(self, name: Optional[str] = None) -> Optional[BaseLLMProvider]:
        """
        Get a provider instance
        
        Args:
            name: Provider name (uses current if not specified)
        
        Returns:
            Provider instance or None if not found
        """
        name = name or self.current_provider
        return self.providers.get(name) if name else None
    
    def set_provider(self, name: str, model: Optional[str] = None) -> bool:
        """
        Set the current provider and optionally model
        
        Args:
            name: Provider name
            model: Optional model to use
        
        Returns:
            True if successful
        """
        if name not in self.providers:
            logger.error(f"Provider {name} not found")
            return False
        
        self.current_provider = name
        
        if model:
            provider = self.providers[name]
            if provider.get_model_info(model):
                self.current_model = model
            else:
                logger.warning(f"Model {model} not found in provider {name}")
                self.current_model = None
        else:
            self.current_model = None
        
        logger.info(f"Switched to provider: {name}, model: {model or 'default'}")
        return True
    
    def list_all_models(self) -> Dict[str, List[ModelInfo]]:
        """
        List all available models across all providers
        
        Returns:
            Dictionary mapping provider names to their models
        """
        models = {}
        for name, provider in self.providers.items():
            models[name] = provider.list_models()
        return models
    
    def find_model(self, model_id: str) -> Optional[tuple[str, ModelInfo]]:
        """
        Find a model across all providers
        
        Args:
            model_id: Model identifier to search for
        
        Returns:
            Tuple of (provider_name, model_info) or None if not found
        """
        for name, provider in self.providers.items():
            model_info = provider.get_model_info(model_id)
            if model_info:
                return (name, model_info)
        return None
    
    def find_models_with_capability(self, capability: ModelCapability) -> List[tuple[str, ModelInfo]]:
        """
        Find all models that support a specific capability
        
        Args:
            capability: The capability to search for
        
        Returns:
            List of (provider_name, model_info) tuples
        """
        results = []
        for name, provider in self.providers.items():
            for model in provider.list_models():
                if capability in model.capabilities:
                    results.append((name, model))
        return results
    
    def set_fallback_chain(self, providers: List[str]):
        """
        Set the fallback chain for handling failures
        
        Args:
            providers: Ordered list of provider names to try
        """
        # Validate all providers exist
        for name in providers:
            if name not in self.providers:
                raise ValueError(f"Provider {name} not registered")
        
        self.fallback_chain = providers
        logger.info(f"Set fallback chain: {providers}")
    
    def complete(self, request: LLMRequest, provider: Optional[str] = None,
                 use_fallback: bool = True) -> LLMResponse:
        """
        Make a completion request
        
        Args:
            request: The LLM request
            provider: Optional provider to use (uses current if not specified)
            use_fallback: Whether to use fallback chain on failure
        
        Returns:
            LLM response
        """
        provider_name = provider or self.current_provider
        
        if not provider_name:
            raise ValueError("No provider set")
        
        # Set model if not specified in request
        if not request.model and self.current_model:
            request.model = self.current_model
        
        # Try primary provider
        provider_instance = self.providers.get(provider_name)
        if not provider_instance:
            raise ValueError(f"Provider {provider_name} not found")
        
        try:
            response = provider_instance.complete(request)
            logger.info(f"Completion successful with provider {provider_name}")
            return response
        except Exception as e:
            logger.error(f"Provider {provider_name} failed: {str(e)}")
            
            # Try fallback chain if enabled
            if use_fallback and self.fallback_chain:
                for fallback_name in self.fallback_chain:
                    if fallback_name == provider_name:
                        continue  # Skip the one that just failed
                    
                    try:
                        fallback_provider = self.providers[fallback_name]
                        response = fallback_provider.complete(request)
                        logger.info(f"Fallback successful with provider {fallback_name}")
                        return response
                    except Exception as fallback_e:
                        logger.error(f"Fallback provider {fallback_name} failed: {str(fallback_e)}")
                        continue
            
            # All attempts failed
            raise e
    
    async def complete_async(self, request: LLMRequest, provider: Optional[str] = None,
                            use_fallback: bool = True) -> LLMResponse:
        """
        Make an async completion request
        
        Args:
            request: The LLM request
            provider: Optional provider to use (uses current if not specified)
            use_fallback: Whether to use fallback chain on failure
        
        Returns:
            LLM response
        """
        provider_name = provider or self.current_provider
        
        if not provider_name:
            raise ValueError("No provider set")
        
        # Set model if not specified in request
        if not request.model and self.current_model:
            request.model = self.current_model
        
        # Try primary provider
        provider_instance = self.providers.get(provider_name)
        if not provider_instance:
            raise ValueError(f"Provider {provider_name} not found")
        
        try:
            response = await provider_instance.complete_async(request)
            logger.info(f"Async completion successful with provider {provider_name}")
            return response
        except Exception as e:
            logger.error(f"Provider {provider_name} failed: {str(e)}")
            
            # Try fallback chain if enabled
            if use_fallback and self.fallback_chain:
                for fallback_name in self.fallback_chain:
                    if fallback_name == provider_name:
                        continue
                    
                    try:
                        fallback_provider = self.providers[fallback_name]
                        response = await fallback_provider.complete_async(request)
                        logger.info(f"Fallback successful with provider {fallback_name}")
                        return response
                    except Exception as fallback_e:
                        logger.error(f"Fallback provider {fallback_name} failed: {str(fallback_e)}")
                        continue
            
            # All attempts failed
            raise e
    
    async def stream_complete_async(self, request: LLMRequest, 
                                   provider: Optional[str] = None) -> AsyncGenerator[str, None]:
        """
        Make a streaming completion request
        
        Args:
            request: The LLM request
            provider: Optional provider to use (uses current if not specified)
        
        Yields:
            Response chunks
        """
        provider_name = provider or self.current_provider
        
        if not provider_name:
            raise ValueError("No provider set")
        
        # Set model if not specified in request
        if not request.model and self.current_model:
            request.model = self.current_model
        
        provider_instance = self.providers.get(provider_name)
        if not provider_instance:
            raise ValueError(f"Provider {provider_name} not found")
        
        async for chunk in provider_instance.stream_complete_async(request):
            yield chunk
    
    def calculate_cost(self, usage: Dict[str, int], model_id: str = None,
                      provider: str = None) -> float:
        """
        Calculate cost for a request
        
        Args:
            usage: Token usage dictionary
            model_id: Model that was used
            provider: Provider name
        
        Returns:
            Cost in dollars
        """
        provider_name = provider or self.current_provider
        model_id = model_id or self.current_model
        
        if not provider_name or not model_id:
            return 0.0
        
        provider_instance = self.providers.get(provider_name)
        if not provider_instance:
            return 0.0
        
        return provider_instance.calculate_cost(usage, model_id)
    
    def get_cheapest_model(self, min_context: int = 0,
                          capability: Optional[ModelCapability] = None) -> Optional[tuple[str, ModelInfo]]:
        """
        Find the cheapest model meeting requirements
        
        Args:
            min_context: Minimum context window required
            capability: Required capability
        
        Returns:
            Tuple of (provider_name, model_info) or None
        """
        candidates = []
        
        for provider_name, provider in self.providers.items():
            for model in provider.list_models():
                # Check requirements
                if model.context_window < min_context:
                    continue
                if capability and capability not in model.capabilities:
                    continue
                
                # Calculate average cost
                avg_cost = (model.cost_per_1k_input + model.cost_per_1k_output) / 2
                candidates.append((avg_cost, provider_name, model))
        
        if not candidates:
            return None
        
        # Sort by cost and return cheapest
        candidates.sort(key=lambda x: x[0])
        return (candidates[0][1], candidates[0][2])
    
    def __repr__(self) -> str:
        provider_list = ", ".join(self.providers.keys())
        return f"LLMProviderManager(providers=[{provider_list}], current={self.current_provider})"
