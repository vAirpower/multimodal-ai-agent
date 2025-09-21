"""
Anthropic (Claude) LLM Provider Implementation
"""

import os
import asyncio
import logging
from typing import Dict, List, Any, Optional, AsyncGenerator
from anthropic import Anthropic, AsyncAnthropic
# Import types - handle different SDK versions
try:
    from anthropic.types import MessageParam
    from anthropic.types.beta import ToolsBetaMessage
except ImportError:
    # Fallback for different SDK versions
    MessageParam = dict
    ToolsBetaMessage = dict

from .base_provider import (
    BaseProvider, 
    ModelCapability, 
    ModelInfo, 
    LLMRequest, 
    LLMResponse
)

logger = logging.getLogger(__name__)


class AnthropicProvider(BaseProvider):
    """Provider implementation for Anthropic's Claude models"""
    
    # Model information as of September 2025
    MODELS = {
        "claude-3-5-sonnet-20241022": ModelInfo(
            provider="anthropic",
            model_id="claude-3-5-sonnet-20241022",
            display_name="Claude 3.5 Sonnet (Latest)",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING,
                ModelCapability.CODE_EXECUTION
            ],
            context_window=200000,
            max_output_tokens=8192,
            cost_per_1k_input=0.003,
            cost_per_1k_output=0.015,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Latest and most capable Claude 3.5 Sonnet model"
        ),
        "claude-3-5-sonnet-20240620": ModelInfo(
            provider="anthropic",
            model_id="claude-3-5-sonnet-20240620",
            display_name="Claude 3.5 Sonnet (June 2024)",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING,
                ModelCapability.CODE_EXECUTION
            ],
            context_window=200000,
            max_output_tokens=8192,
            cost_per_1k_input=0.003,
            cost_per_1k_output=0.015,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Previous Claude 3.5 Sonnet model with 200k context window"
        ),
        "claude-3-opus-20240229": ModelInfo(
            provider="anthropic",
            model_id="claude-3-opus-20240229",
            display_name="Claude 3 Opus",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=200000,
            max_output_tokens=4096,
            cost_per_1k_input=0.015,
            cost_per_1k_output=0.075,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Most capable Claude 3 model"
        ),
        "claude-3-sonnet-20240229": ModelInfo(
            provider="anthropic",
            model_id="claude-3-sonnet-20240229",
            display_name="Claude 3 Sonnet",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=200000,
            max_output_tokens=4096,
            cost_per_1k_input=0.003,
            cost_per_1k_output=0.015,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Balanced model for most tasks"
        ),
        "claude-3-haiku-20240307": ModelInfo(
            provider="anthropic",
            model_id="claude-3-haiku-20240307",
            display_name="Claude 3 Haiku",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.STREAMING
            ],
            context_window=200000,
            max_output_tokens=4096,
            cost_per_1k_input=0.00025,
            cost_per_1k_output=0.00125,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Fast and efficient model"
        ),
        "claude-2.1": ModelInfo(
            provider="anthropic",
            model_id="claude-2.1",
            display_name="Claude 2.1",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.STREAMING
            ],
            context_window=200000,
            max_output_tokens=4096,
            cost_per_1k_input=0.008,
            cost_per_1k_output=0.024,
            supports_system_message=True,
            supports_multiple_images=False,
            description="Previous generation model"
        ),
        "claude-instant-1.2": ModelInfo(
            provider="anthropic",
            model_id="claude-instant-1.2",
            display_name="Claude Instant 1.2",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.STREAMING
            ],
            context_window=100000,
            max_output_tokens=4096,
            cost_per_1k_input=0.0008,
            cost_per_1k_output=0.0024,
            supports_system_message=True,
            supports_multiple_images=False,
            description="Fast, affordable model"
        )
    }
    
    def __init__(self, api_key: str = None, **kwargs):
        """
        Initialize Anthropic provider
        
        Args:
            api_key: Anthropic API key (or set ANTHROPIC_API_KEY env var)
            **kwargs: Additional configuration
        """
        api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("Anthropic API key is required")
        
        super().__init__(api_key, **kwargs)
        
        # Initialize clients
        self.client = Anthropic(api_key=api_key)
        self.async_client = AsyncAnthropic(api_key=api_key)
        
        # Default model - use environment variable or latest model
        self.default_model = kwargs.get('default_model', 
                                       os.getenv('DEFAULT_MODEL', 'claude-3-5-sonnet-20241022'))
    
    @property
    def provider_name(self) -> str:
        """Return the name of this provider"""
        return "anthropic"
    
    def list_models(self) -> List[ModelInfo]:
        """List all available Anthropic models"""
        return list(self.MODELS.values())
    
    def get_model_info(self, model_id: str) -> Optional[ModelInfo]:
        """Get information about a specific model"""
        return self.MODELS.get(model_id)
    
    def _convert_messages(self, request: LLMRequest) -> tuple:
        """
        Convert standardized messages to Anthropic format
        
        Returns:
            Tuple of (messages, system_message)
        """
        messages = []
        system_message = request.system_message or ""
        
        for msg in request.messages:
            role = msg['role']
            content = msg['content']
            
            # Extract system messages
            if role == 'system':
                system_message = content if not system_message else f"{system_message}\n\n{content}"
                continue
            
            # Convert assistant/user messages
            if role in ['user', 'assistant']:
                # Handle multimodal content
                if isinstance(content, list):
                    anthropic_content = []
                    for item in content:
                        if item.get('type') == 'text':
                            anthropic_content.append({
                                'type': 'text',
                                'text': item['text']
                            })
                        elif item.get('type') == 'image':
                            anthropic_content.append({
                                'type': 'image',
                                'source': {
                                    'type': 'base64',
                                    'media_type': item.get('media_type', 'image/jpeg'),
                                    'data': item['data']
                                }
                            })
                    messages.append({
                        'role': role,
                        'content': anthropic_content
                    })
                else:
                    messages.append({
                        'role': role,
                        'content': content
                    })
        
        return messages, system_message
    
    def complete(self, request: LLMRequest) -> LLMResponse:
        """Synchronous completion request"""
        self.validate_request(request)
        
        model_id = request.model or self.default_model
        messages, system_message = self._convert_messages(request)
        
        try:
            # Prepare request parameters
            params = {
                'model': model_id,
                'messages': messages,
                'max_tokens': request.max_tokens or 4096,
                'temperature': request.temperature
            }
            
            if system_message:
                params['system'] = system_message
            
            if request.top_p is not None:
                params['top_p'] = request.top_p
            
            if request.stop_sequences:
                params['stop_sequences'] = request.stop_sequences
            
            # Handle function calling
            if request.functions:
                tools = []
                for func in request.functions:
                    tools.append({
                        'name': func['name'],
                        'description': func.get('description', ''),
                        'input_schema': func.get('parameters', {})
                    })
                params['tools'] = tools
                
                if request.function_call:
                    if isinstance(request.function_call, str):
                        params['tool_choice'] = {'type': request.function_call}
                    else:
                        params['tool_choice'] = {
                            'type': 'tool',
                            'name': request.function_call['name']
                        }
            
            # Make the API call
            response = self.client.messages.create(**params)
            
            # Process response
            content = ""
            function_call = None
            
            # Handle different response content formats
            if hasattr(response, 'content'):
                for block in response.content:
                    # Check block type by attributes or type field
                    if hasattr(block, 'text'):
                        content += block.text
                    elif hasattr(block, 'type'):
                        if block.type == 'text':
                            content += getattr(block, 'text', '')
                        elif block.type == 'tool_use':
                            function_call = {
                                'id': getattr(block, 'id', ''),
                                'name': getattr(block, 'name', ''),
                                'arguments': getattr(block, 'input', {})
                            }
            
            return LLMResponse(
                content=content,
                model=model_id,
                provider=self.provider_name,
                usage={
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens,
                    'total_tokens': response.usage.input_tokens + response.usage.output_tokens
                },
                finish_reason=response.stop_reason or 'stop',
                function_call=function_call,
                metadata={
                    'id': response.id,
                    'stop_sequence': response.stop_sequence
                },
                raw_response=response
            )
            
        except Exception as e:
            self.handle_error(e)
    
    async def complete_async(self, request: LLMRequest) -> LLMResponse:
        """Asynchronous completion request"""
        self.validate_request(request)
        
        model_id = request.model or self.default_model
        messages, system_message = self._convert_messages(request)
        
        try:
            # Prepare request parameters
            params = {
                'model': model_id,
                'messages': messages,
                'max_tokens': request.max_tokens or 4096,
                'temperature': request.temperature
            }
            
            if system_message:
                params['system'] = system_message
            
            if request.top_p is not None:
                params['top_p'] = request.top_p
            
            if request.stop_sequences:
                params['stop_sequences'] = request.stop_sequences
            
            # Handle function calling
            if request.functions:
                tools = []
                for func in request.functions:
                    tools.append({
                        'name': func['name'],
                        'description': func.get('description', ''),
                        'input_schema': func.get('parameters', {})
                    })
                params['tools'] = tools
                
                if request.function_call:
                    if isinstance(request.function_call, str):
                        params['tool_choice'] = {'type': request.function_call}
                    else:
                        params['tool_choice'] = {
                            'type': 'tool',
                            'name': request.function_call['name']
                        }
            
            # Make the API call
            response = await self.async_client.messages.create(**params)
            
            # Process response
            content = ""
            function_call = None
            
            # Handle different response content formats
            if hasattr(response, 'content'):
                for block in response.content:
                    # Check block type by attributes or type field
                    if hasattr(block, 'text'):
                        content += block.text
                    elif hasattr(block, 'type'):
                        if block.type == 'text':
                            content += getattr(block, 'text', '')
                        elif block.type == 'tool_use':
                            function_call = {
                                'id': getattr(block, 'id', ''),
                                'name': getattr(block, 'name', ''),
                                'arguments': getattr(block, 'input', {})
                            }
            
            return LLMResponse(
                content=content,
                model=model_id,
                provider=self.provider_name,
                usage={
                    'input_tokens': response.usage.input_tokens,
                    'output_tokens': response.usage.output_tokens,
                    'total_tokens': response.usage.input_tokens + response.usage.output_tokens
                },
                finish_reason=response.stop_reason or 'stop',
                function_call=function_call,
                metadata={
                    'id': response.id,
                    'stop_sequence': response.stop_sequence
                },
                raw_response=response
            )
            
        except Exception as e:
            self.handle_error(e)
    
    async def stream_complete_async(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """Streaming completion request"""
        self.validate_request(request)
        
        model_id = request.model or self.default_model
        messages, system_message = self._convert_messages(request)
        
        try:
            # Prepare request parameters
            params = {
                'model': model_id,
                'messages': messages,
                'max_tokens': request.max_tokens or 4096,
                'temperature': request.temperature,
                'stream': True
            }
            
            if system_message:
                params['system'] = system_message
            
            if request.top_p is not None:
                params['top_p'] = request.top_p
            
            if request.stop_sequences:
                params['stop_sequences'] = request.stop_sequences
            
            # Make streaming API call
            async with self.async_client.messages.stream(**params) as stream:
                async for text in stream.text_stream:
                    yield text
                    
        except Exception as e:
            self.handle_error(e)
