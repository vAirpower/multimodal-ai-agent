"""
Calculator Tool for mathematical computations.
Provides safe mathematical evaluation capabilities to the agent.
"""

import re
import math
import operator
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import logging
import ast

from backend.tools.base_tool import BaseTool, ToolConfig, ToolResult

logger = logging.getLogger(__name__)


@dataclass
class CalculatorConfig(ToolConfig):
    """Configuration for calculator tool."""
    
    max_expression_length: int = 500
    allowed_functions: List[str] = None
    precision: int = 10
    timeout_seconds: float = 5.0
    
    def __post_init__(self):
        super().__post_init__()
        if self.allowed_functions is None:
            self.allowed_functions = [
                'abs', 'round', 'min', 'max', 'sum',
                'pow', 'sqrt', 'exp', 'log', 'log10',
                'sin', 'cos', 'tan', 'asin', 'acos', 'atan',
                'degrees', 'radians', 'pi', 'e'
            ]


class CalculatorTool(BaseTool):
    """
    Calculator tool for performing mathematical computations.
    
    Features:
    - Safe expression evaluation
    - Support for basic arithmetic
    - Mathematical functions (trig, log, etc.)
    - Unit conversions
    - Statistical calculations
    """
    
    def __init__(self, config: Optional[CalculatorConfig] = None):
        """Initialize calculator tool."""
        if config is None:
            config = CalculatorConfig(
                name="calculator",
                description="Perform mathematical calculations",
                version="1.0.0"
            )
        super().__init__(config)
        
        # Safe math functions
        self.safe_functions = {
            'abs': abs,
            'round': round,
            'min': min,
            'max': max,
            'sum': sum,
            'pow': pow,
            'sqrt': math.sqrt,
            'exp': math.exp,
            'log': math.log,
            'log10': math.log10,
            'sin': math.sin,
            'cos': math.cos,
            'tan': math.tan,
            'asin': math.asin,
            'acos': math.acos,
            'atan': math.atan,
            'degrees': math.degrees,
            'radians': math.radians,
            'pi': math.pi,
            'e': math.e,
            'factorial': math.factorial,
            'gcd': math.gcd,
            'lcm': getattr(math, 'lcm', None),  # Python 3.9+
            'ceil': math.ceil,
            'floor': math.floor
        }
        
        # Safe operators
        self.safe_operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
            ast.USub: operator.neg,
            ast.UAdd: operator.pos,
        }
        
    def get_schema(self) -> Dict[str, Any]:
        """Get tool schema for validation."""
        return {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression to evaluate"
                },
                "operation": {
                    "type": "string",
                    "enum": ["evaluate", "convert", "statistics"],
                    "description": "Type of calculation",
                    "default": "evaluate"
                },
                "unit_from": {
                    "type": "string",
                    "description": "Source unit for conversion"
                },
                "unit_to": {
                    "type": "string",
                    "description": "Target unit for conversion"
                },
                "values": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "Values for statistical operations"
                }
            },
            "required": ["expression"]
        }
        
    async def _execute_internal(self, **kwargs) -> ToolResult:
        """Execute calculator operation."""
        operation = kwargs.get('operation', 'evaluate')
        
        try:
            if operation == 'evaluate':
                return await self._evaluate_expression(kwargs['expression'])
            elif operation == 'convert':
                return await self._convert_units(
                    kwargs['expression'],
                    kwargs.get('unit_from'),
                    kwargs.get('unit_to')
                )
            elif operation == 'statistics':
                return await self._calculate_statistics(
                    kwargs.get('values', [])
                )
            else:
                return ToolResult(
                    success=False,
                    error=f"Unknown operation: {operation}"
                )
                
        except Exception as e:
            logger.error(f"Calculator error: {e}")
            return ToolResult(
                success=False,
                error=str(e)
            )
    
    async def _evaluate_expression(self, expression: str) -> ToolResult:
        """Safely evaluate mathematical expression."""
        try:
            # Clean expression
            expression = expression.strip()
            
            # Check length
            if len(expression) > self.config.max_expression_length:
                return ToolResult(
                    success=False,
                    error="Expression too long"
                )
            
            # Parse and evaluate safely
            result = self._safe_eval(expression)
            
            # Format result
            if isinstance(result, float):
                # Round to configured precision
                result = round(result, self.config.precision)
                
            return ToolResult(
                success=True,
                data={
                    'expression': expression,
                    'result': result,
                    'type': type(result).__name__
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Evaluation error: {str(e)}"
            )
    
    def _safe_eval(self, expression: str) -> Any:
        """
        Safely evaluate mathematical expression using AST.
        """
        # Parse expression
        try:
            node = ast.parse(expression, mode='eval').body
        except SyntaxError as e:
            raise ValueError(f"Invalid expression syntax: {e}")
        
        # Evaluate AST node
        return self._eval_node(node)
    
    def _eval_node(self, node):
        """Recursively evaluate AST node."""
        if isinstance(node, ast.Constant):  # Python 3.8+
            return node.value
        elif isinstance(node, ast.Num):  # Python 3.7
            return node.n
        elif isinstance(node, ast.Name):
            # Check for allowed constants
            if node.id == 'pi':
                return math.pi
            elif node.id == 'e':
                return math.e
            else:
                raise ValueError(f"Name '{node.id}' not allowed")
        elif isinstance(node, ast.BinOp):
            # Binary operation
            op = self.safe_operators.get(type(node.op))
            if op is None:
                raise ValueError(f"Operator {node.op} not allowed")
            left = self._eval_node(node.left)
            right = self._eval_node(node.right)
            return op(left, right)
        elif isinstance(node, ast.UnaryOp):
            # Unary operation
            op = self.safe_operators.get(type(node.op))
            if op is None:
                raise ValueError(f"Unary operator {node.op} not allowed")
            operand = self._eval_node(node.operand)
            return op(operand)
        elif isinstance(node, ast.Call):
            # Function call
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
                if func_name not in self.safe_functions:
                    raise ValueError(f"Function '{func_name}' not allowed")
                func = self.safe_functions[func_name]
                args = [self._eval_node(arg) for arg in node.args]
                return func(*args)
            else:
                raise ValueError("Complex function calls not allowed")
        elif isinstance(node, ast.List):
            # List literal
            return [self._eval_node(elem) for elem in node.elts]
        elif isinstance(node, ast.Tuple):
            # Tuple literal
            return tuple(self._eval_node(elem) for elem in node.elts)
        else:
            raise ValueError(f"Node type {type(node)} not allowed")
    
    async def _convert_units(
        self,
        value: str,
        unit_from: str,
        unit_to: str
    ) -> ToolResult:
        """Convert between units."""
        try:
            # Parse value
            if isinstance(value, str):
                value = float(value)
            
            # Unit conversion mappings
            conversions = {
                # Length
                ('m', 'ft'): 3.28084,
                ('ft', 'm'): 0.3048,
                ('m', 'km'): 0.001,
                ('km', 'm'): 1000,
                ('m', 'mi'): 0.000621371,
                ('mi', 'm'): 1609.34,
                ('in', 'cm'): 2.54,
                ('cm', 'in'): 0.393701,
                
                # Weight
                ('kg', 'lb'): 2.20462,
                ('lb', 'kg'): 0.453592,
                ('g', 'oz'): 0.035274,
                ('oz', 'g'): 28.3495,
                
                # Temperature (special handling)
                ('c', 'f'): lambda x: x * 9/5 + 32,
                ('f', 'c'): lambda x: (x - 32) * 5/9,
                ('c', 'k'): lambda x: x + 273.15,
                ('k', 'c'): lambda x: x - 273.15,
                
                # Volume
                ('l', 'gal'): 0.264172,
                ('gal', 'l'): 3.78541,
                ('ml', 'oz'): 0.033814,
                ('oz', 'ml'): 29.5735,
            }
            
            # Normalize units
            unit_from = unit_from.lower()
            unit_to = unit_to.lower()
            
            # Look for conversion
            key = (unit_from, unit_to)
            if key in conversions:
                factor = conversions[key]
                if callable(factor):
                    result = factor(value)
                else:
                    result = value * factor
                    
                return ToolResult(
                    success=True,
                    data={
                        'value': value,
                        'unit_from': unit_from,
                        'unit_to': unit_to,
                        'result': result,
                        'formatted': f"{value} {unit_from} = {result:.4f} {unit_to}"
                    }
                )
            else:
                return ToolResult(
                    success=False,
                    error=f"Conversion from {unit_from} to {unit_to} not supported"
                )
                
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Conversion error: {str(e)}"
            )
    
    async def _calculate_statistics(self, values: List[float]) -> ToolResult:
        """Calculate statistical measures."""
        try:
            if not values:
                return ToolResult(
                    success=False,
                    error="No values provided"
                )
            
            # Convert to floats
            values = [float(v) for v in values]
            
            # Calculate statistics
            stats = {
                'count': len(values),
                'sum': sum(values),
                'mean': sum(values) / len(values),
                'min': min(values),
                'max': max(values),
                'range': max(values) - min(values)
            }
            
            # Calculate median
            sorted_values = sorted(values)
            n = len(sorted_values)
            if n % 2 == 0:
                stats['median'] = (sorted_values[n//2 - 1] + sorted_values[n//2]) / 2
            else:
                stats['median'] = sorted_values[n//2]
            
            # Calculate variance and std dev
            mean = stats['mean']
            variance = sum((x - mean) ** 2 for x in values) / len(values)
            stats['variance'] = variance
            stats['std_dev'] = math.sqrt(variance)
            
            # Mode (most common value)
            from collections import Counter
            counter = Counter(values)
            mode_data = counter.most_common(1)
            if mode_data:
                stats['mode'] = mode_data[0][0]
                stats['mode_count'] = mode_data[0][1]
            
            return ToolResult(
                success=True,
                data={
                    'values': values,
                    'statistics': stats
                }
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Statistics error: {str(e)}"
            )
    
    def __str__(self) -> str:
        """String representation."""
        return f"CalculatorTool(precision={self.config.precision})"
