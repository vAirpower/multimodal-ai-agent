"""
OpenAI (GPT) LLM Provider Implementation
"""

import os
import asyncio
import logging
import json
from typing import Dict, List, Any, Optional, AsyncGenerator
from openai import OpenAI, AsyncOpenAI
from openai.types.chat import ChatCompletion, ChatCompletionMessage

from .base_provider import (
    BaseLLMProvider, 
    ModelCapability, 
    ModelInfo, 
    LLMRequest, 
    LLMResponse
)

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseLLMProvider):
    """Provider implementation for OpenAI's GPT models"""
    
    # Model information as of August 2025
    MODELS = {
        "gpt-4o": ModelInfo(
            provider="openai",
            model_id="gpt-4o",
            display_name="GPT-4 Omni",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING,
                ModelCapability.CODE_EXECUTION
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.005,
            cost_per_1k_output=0.015,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Most capable multimodal model"
        ),
        "gpt-4o-mini": ModelInfo(
            provider="openai",
            model_id="gpt-4o-mini",
            display_name="GPT-4 Omni Mini",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=128000,
            max_output_tokens=16384,
            cost_per_1k_input=0.00015,
            cost_per_1k_output=0.0006,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Affordable multimodal model"
        ),
        "gpt-4-turbo": ModelInfo(
            provider="openai",
            model_id="gpt-4-turbo",
            display_name="GPT-4 Turbo",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.VISION,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=128000,
            max_output_tokens=4096,
            cost_per_1k_input=0.01,
            cost_per_1k_output=0.03,
            supports_system_message=True,
            supports_multiple_images=True,
            description="Previous generation turbo model"
        ),
        "gpt-4": ModelInfo(
            provider="openai",
            model_id="gpt-4",
            display_name="GPT-4",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=8192,
            max_output_tokens=4096,
            cost_per_1k_input=0.03,
            cost_per_1k_output=0.06,
            supports_system_message=True,
            supports_multiple_images=False,
            description="Original GPT-4 model"
        ),
        "gpt-3.5-turbo": ModelInfo(
            provider="openai",
            model_id="gpt-3.5-turbo",
            display_name="GPT-3.5 Turbo",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=16385,
            max_output_tokens=4096,
            cost_per_1k_input=0.0005,
            cost_per_1k_output=0.0015,
            supports_system_message=True,
            supports_multiple_images=False,
            description="Fast and affordable model"
        ),
        "gpt-3.5-turbo-16k": ModelInfo(
            provider="openai",
            model_id="gpt-3.5-turbo-16k",
            display_name="GPT-3.5 Turbo 16K",
            capabilities=[
                ModelCapability.CHAT,
                ModelCapability.FUNCTION_CALLING,
                ModelCapability.STREAMING
            ],
            context_window=16385,
            max_output_tokens=4096,
            cost_per_1k_input=0.003,
            cost_per_1k_output=0.004,
            supports_system_message=True,
            supports_multiple_images=False,
            description="Extended context GPT-3.5"
        )
    }
    
    def __init__(self, api_key: str = None, **kwargs):
        """
        Initialize OpenAI provider
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            **kwargs: Additional configuration
        """
        api_key = api_key or os.getenv('OPENAI_API_KEY')
        if not api_key:
            raise ValueError("OpenAI API key is required")
        
        super().__init__(api_key, **kwargs)
        
        # Initialize clients
        self.client = OpenAI(api_key=api_key)
        self.async_client = AsyncOpenAI(api_key=api_key)
        
        # Default model
        self.default_model = kwargs.get('default_model', 'gpt-4o')
        
        # Optional: Set organization ID
        org_id = kwargs.get('organization') or os.getenv('OPENAI_ORG_ID')
        if org_id:
            self.client.organization = org_id
            self.async_client.organization = org_id
    
    @property
    def provider_name(self) -> str:
        """Return the name of this provider"""
        return "openai"
    
    def list_models(self) -> List[ModelInfo]:
        """List all available OpenAI models"""
        return list(self.MODELS.values())
    
    def get_model_info(self, model_id: str) -> Optional[ModelInfo]:
        """Get information about a specific model"""
        return self.MODELS.get(model_id)
    
    def _convert_messages(self, request: LLMRequest) -> List[Dict[str, Any]]:
        """
        Convert standardized messages to OpenAI format
        """
        messages = []
        
        # Add system message if provided
        if request.system_message:
            messages.append({
                'role': 'system',
                'content': request.system_message
            })
        
        for msg in request.messages:
            role = msg['role']
            content = msg['content']
            
            # Handle multimodal content
            if isinstance(content, list):
                openai_content = []
                for item in content:
                    if item.get('type') == 'text':
                        openai_content.append({
                            'type': 'text',
                            'text': item['text']
                        })
                    elif item.get('type') == 'image':
                        # OpenAI expects image_url format
                        image_data = item['data']
                        media_type = item.get('media_type', 'image/jpeg')
                        openai_content.append({
                            'type': 'image_url',
                            'image_url': {
                                'url': f"data:{media_type};base64,{image_data}"
                            }
                        })
                messages.append({
                    'role': role,
                    'content': openai_content
                })
            else:
                messages.append({
                    'role': role,
                    'content': content
                })
        
        return messages
    
    def complete(self, request: LLMRequest) -> LLMResponse:
        """Synchronous completion request"""
        self.validate_request(request)
        
        model_id = request.model or self.default_model
        messages = self._convert_messages(request)
        
        try:
            # Prepare request parameters
            params = {
                'model': model_id,
                'messages': messages,
                'temperature': request.temperature
            }
            
            if request.max_tokens:
                params['max_tokens'] = request.max_tokens
            
            if request.top_p is not None:
                params['top_p'] = request.top_p
            
            if request.stop_sequences:
                params['stop'] = request.stop_sequences
            
            # Handle function calling
            if request.functions:
                tools = []
                for func in request.functions:
                    tools.append({
                        'type': 'function',
                        'function': {
                            'name': func['name'],
                            'description': func.get('description', ''),
                            'parameters': func.get('parameters', {})
                        }
                    })
                params['tools'] = tools
                
                if request.function_call:
                    if isinstance(request.function_call, str):
                        params['tool_choice'] = request.function_call
                    else:
                        params['tool_choice'] = {
                            'type': 'function',
                            'function': {'name': request.function_call['name']}
                        }
            
            # Make the API call
            response = self.client.chat.completions.create(**params)
            
            # Process response
            message = response.choices[0].message
            content = message.content or ""
            function_call = None
            
            # Check for tool calls
            if message.tool_calls:
                tool_call = message.tool_calls[0]
                if tool_call.function:
                    function_call = {
                        'id': tool_call.id,
                        'name': tool_call.function.name,
                        'arguments': json.loads(tool_call.function.arguments)
                    }
            
            return LLMResponse(
                content=content,
                model=model_id,
                provider=self.provider_name,
                usage={
                    'input_tokens': response.usage.prompt_tokens,
                    'output_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                finish_reason=response.choices[0].finish_reason,
                function_call=function_call,
                metadata={
                    'id': response.id,
                    'created': response.created,
                    'system_fingerprint': response.system_fingerprint
                },
                raw_response=response
            )
            
        except Exception as e:
            self.handle_error(e)
    
    async def complete_async(self, request: LLMRequest) -> LLMResponse:
        """Asynchronous completion request"""
        self.validate_request(request)
        
        model_id = request.model or self.default_model
        messages = self._convert_messages(request)
        
        try:
            # Prepare request parameters
            params = {
                'model': model_id,
                'messages': messages,
                'temperature': request.temperature
            }
            
            if request.max_tokens:
                params['max_tokens'] = request.max_tokens
            
            if request.top_p is not None:
                params['top_p'] = request.top_p
            
            if request.stop_sequences:
                params['stop'] = request.stop_sequences
            
            # Handle function calling
            if request.functions:
                tools = []
                for func in request.functions:
                    tools.append({
                        'type': 'function',
                        'function': {
                            'name': func['name'],
                            'description': func.get('description', ''),
                            'parameters': func.get('parameters', {})
                        }
                    })
                params['tools'] = tools
                
                if request.function_call:
                    if isinstance(request.function_call, str):
                        params['tool_choice'] = request.function_call
                    else:
                        params['tool_choice'] = {
                            'type': 'function',
                            'function': {'name': request.function_call['name']}
                        }
            
            # Make the API call
            response = await self.async_client.chat.completions.create(**params)
            
            # Process response
            message = response.choices[0].message
            content = message.content or ""
            function_call = None
            
            # Check for tool calls
            if message.tool_calls:
                tool_call = message.tool_calls[0]
                if tool_call.function:
                    function_call = {
                        'id': tool_call.id,
                        'name': tool_call.function.name,
                        'arguments': json.loads(tool_call.function.arguments)
                    }
            
            return LLMResponse(
                content=content,
                model=model_id,
                provider=self.provider_name,
                usage={
                    'input_tokens': response.usage.prompt_tokens,
                    'output_tokens': response.usage.completion_tokens,
                    'total_tokens': response.usage.total_tokens
                },
                finish_reason=response.choices[0].finish_reason,
                function_call=function_call,
                metadata={
                    'id': response.id,
                    'created': response.created,
                    'system_fingerprint': response.system_fingerprint
                },
                raw_response=response
            )
            
        except Exception as e:
            self.handle_error(e)
    
    async def stream_complete_async(self, request: LLMRequest) -> AsyncGenerator[str, None]:
        """Streaming completion request"""
        self.validate_request(request)
        
        model_id = request.model or self.default_model
        messages = self._convert_messages(request)
        
        try:
            # Prepare request parameters
            params = {
                'model': model_id,
                'messages': messages,
                'temperature': request.temperature,
                'stream': True
            }
            
            if request.max_tokens:
                params['max_tokens'] = request.max_tokens
            
            if request.top_p is not None:
                params['top_p'] = request.top_p
            
            if request.stop_sequences:
                params['stop'] = request.stop_sequences
            
            # Make streaming API call
            stream = await self.async_client.chat.completions.create(**params)
            
            async for chunk in stream:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
                    
        except Exception as e:
            self.handle_error(e)
    
    def get_embeddings(self, texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """
        Get embeddings for a list of texts
        
        Args:
            texts: List of texts to embed
            model: Embedding model to use
        
        Returns:
            List of embedding vectors
        """
        try:
            response = self.client.embeddings.create(
                input=texts,
                model=model
            )
            
            embeddings = [data.embedding for data in response.data]
            return embeddings
            
        except Exception as e:
            self.handle_error(e)
            return []
    
    async def get_embeddings_async(self, texts: List[str], model: str = "text-embedding-3-small") -> List[List[float]]:
        """
        Get embeddings for a list of texts (async)
        
        Args:
            texts: List of texts to embed
            model: Embedding model to use
        
        Returns:
            List of embedding vectors
        """
        try:
            response = await self.async_client.embeddings.create(
                input=texts,
                model=model
            )
            
            embeddings = [data.embedding for data in response.data]
            return embeddings
            
        except Exception as e:
            self.handle_error(e)
            return []
