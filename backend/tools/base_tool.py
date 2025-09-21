"""
Base Tool Abstract Class

Defines the interface for all tool implementations.
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass, field
from enum import Enum
import logging
import json


logger = logging.getLogger(__name__)


class ToolStatus(Enum):
    """Status of tool execution."""
    SUCCESS = "success"
    FAILED = "failed"
    PENDING = "pending"
    TIMEOUT = "timeout"
    INVALID_INPUT = "invalid_input"


@dataclass
class ToolConfig:
    """Configuration for a tool."""
    name: str
    description: str
    version: str = "1.0.0"
    enabled: bool = True
    timeout_seconds: int = 30
    max_retries: int = 3
    parameters_schema: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_json_schema(self) -> Dict[str, Any]:
        """Convert to JSON schema for function calling."""
        return {
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters_schema
        }


@dataclass
class ToolResult:
    """Result from tool execution."""
    status: ToolStatus
    data: Any
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    execution_time_ms: Optional[int] = None
    
    @property
    def success(self) -> bool:
        """Check if execution was successful."""
        return self.status == ToolStatus.SUCCESS
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "status": self.status.value,
            "data": self.data,
            "error": self.error,
            "metadata": self.metadata,
            "execution_time_ms": self.execution_time_ms
        }


class BaseTool(ABC):
    """Abstract base class for all tools."""
    
    def __init__(self, config: Optional[ToolConfig] = None):
        """
        Initialize the tool.
        
        Args:
            config: Tool configuration
        """
        self.config = config or self._get_default_config()
        self._validate_config()
        logger.info(f"Tool '{self.config.name}' initialized")
        
    @abstractmethod
    def _get_default_config(self) -> ToolConfig:
        """
        Get default configuration for the tool.
        
        Returns:
            Default tool configuration
        """
        pass
        
    @abstractmethod
    async def _execute_impl(self, **kwargs) -> ToolResult:
        """
        Implementation of tool execution.
        
        Args:
            **kwargs: Tool-specific parameters
            
        Returns:
            Tool execution result
        """
        pass
        
    async def execute(self, parameters: Dict[str, Any]) -> ToolResult:
        """
        Execute the tool with given parameters.
        
        Args:
            parameters: Tool parameters
            
        Returns:
            Tool execution result
        """
        if not self.config.enabled:
            return ToolResult(
                status=ToolStatus.FAILED,
                data=None,
                error="Tool is disabled"
            )
            
        # Validate parameters
        validation_result = self._validate_parameters(parameters)
        if not validation_result["valid"]:
            return ToolResult(
                status=ToolStatus.INVALID_INPUT,
                data=None,
                error=validation_result["error"]
            )
            
        # Execute with timeout and retries
        import asyncio
        from datetime import datetime
        
        start_time = datetime.utcnow()
        
        for attempt in range(self.config.max_retries):
            try:
                # Execute with timeout
                result = await asyncio.wait_for(
                    self._execute_impl(**parameters),
                    timeout=self.config.timeout_seconds
                )
                
                # Calculate execution time
                execution_time = (datetime.utcnow() - start_time).total_seconds() * 1000
                result.execution_time_ms = int(execution_time)
                
                # Log successful execution
                logger.info(f"Tool '{self.config.name}' executed successfully in {execution_time:.2f}ms")
                
                return result
                
            except asyncio.TimeoutError:
                logger.warning(f"Tool '{self.config.name}' timeout (attempt {attempt + 1}/{self.config.max_retries})")
                if attempt == self.config.max_retries - 1:
                    return ToolResult(
                        status=ToolStatus.TIMEOUT,
                        data=None,
                        error=f"Tool execution timed out after {self.config.timeout_seconds} seconds"
                    )
                    
            except Exception as e:
                logger.error(f"Tool '{self.config.name}' error (attempt {attempt + 1}/{self.config.max_retries}): {str(e)}")
                if attempt == self.config.max_retries - 1:
                    return ToolResult(
                        status=ToolStatus.FAILED,
                        data=None,
                        error=str(e)
                    )
                    
            # Wait before retry
            if attempt < self.config.max_retries - 1:
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
                
    def _validate_config(self):
        """Validate tool configuration."""
        if not self.config.name:
            raise ValueError("Tool name is required")
        if not self.config.description:
            raise ValueError("Tool description is required")
        if self.config.timeout_seconds <= 0:
            raise ValueError("Timeout must be positive")
        if self.config.max_retries <= 0:
            raise ValueError("Max retries must be positive")
            
    def _validate_parameters(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate tool parameters against schema.
        
        Args:
            parameters: Parameters to validate
            
        Returns:
            Validation result with 'valid' and 'error' keys
        """
        # If no schema defined, accept any parameters
        if not self.config.parameters_schema:
            return {"valid": True}
            
        # Check required parameters
        if "required" in self.config.parameters_schema:
            for required_param in self.config.parameters_schema["required"]:
                if required_param not in parameters:
                    return {
                        "valid": False,
                        "error": f"Missing required parameter: {required_param}"
                    }
                    
        # Check parameter types if properties are defined
        if "properties" in self.config.parameters_schema:
            for param_name, param_value in parameters.items():
                if param_name in self.config.parameters_schema["properties"]:
                    param_schema = self.config.parameters_schema["properties"][param_name]
                    
                    # Simple type validation
                    if "type" in param_schema:
                        expected_type = param_schema["type"]
                        if not self._check_type(param_value, expected_type):
                            return {
                                "valid": False,
                                "error": f"Parameter '{param_name}' has wrong type. Expected {expected_type}"
                            }
                            
        return {"valid": True}
        
    def _check_type(self, value: Any, expected_type: str) -> bool:
        """
        Check if value matches expected type.
        
        Args:
            value: Value to check
            expected_type: Expected type string
            
        Returns:
            True if type matches
        """
        type_map = {
            "string": str,
            "number": (int, float),
            "integer": int,
            "boolean": bool,
            "array": list,
            "object": dict
        }
        
        if expected_type not in type_map:
            return True  # Unknown type, allow it
            
        expected_python_type = type_map[expected_type]
        return isinstance(value, expected_python_type)
        
    def get_info(self) -> Dict[str, Any]:
        """
        Get tool information.
        
        Returns:
            Tool information dictionary
        """
        return {
            "name": self.config.name,
            "description": self.config.description,
            "version": self.config.version,
            "enabled": self.config.enabled,
            "parameters": self.config.parameters_schema,
            "metadata": self.config.metadata
        }
        
    def get_usage_example(self) -> str:
        """
        Get usage example for the tool.
        
        Returns:
            Usage example string
        """
        example = f"Tool: {self.config.name}\n"
        example += f"Description: {self.config.description}\n"
        
        if self.config.parameters_schema.get("properties"):
            example += "Parameters:\n"
            for param_name, param_schema in self.config.parameters_schema["properties"].items():
                required = param_name in self.config.parameters_schema.get("required", [])
                required_str = " (required)" if required else " (optional)"
                example += f"  - {param_name}: {param_schema.get('description', 'No description')}{required_str}\n"
                
        return example
        
    def __repr__(self) -> str:
        """String representation."""
        return f"{self.__class__.__name__}(name='{self.config.name}', version='{self.config.version}')"
