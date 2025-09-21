"""
Prompt Manager

Manages system prompts, templates, and prompt engineering for the agent.
"""

import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


logger = logging.getLogger(__name__)


class PromptType(Enum):
    """Types of prompts in the system."""
    SYSTEM = "system"
    THINKING = "thinking"
    ACTING = "acting"
    OBSERVING = "observing"
    TOOL_USE = "tool_use"
    MEMORY = "memory"
    DOCUMENT = "document"
    IMAGE = "image"
    CONVERSATION = "conversation"


@dataclass
class PromptTemplate:
    """Template for generating prompts."""
    name: str
    type: PromptType
    template: str
    variables: List[str] = field(default_factory=list)
    description: Optional[str] = None
    version: str = "1.0.0"
    metadata: Dict[str, Any] = field(default_factory=dict)


class PromptManager:
    """Manages prompts and templates for the agent system."""
    
    def __init__(self):
        """Initialize the prompt manager with default templates."""
        self.templates: Dict[str, PromptTemplate] = {}
        self._initialize_default_templates()
        logger.info("Prompt manager initialized")
        
    def _initialize_default_templates(self):
        """Initialize default prompt templates."""
        
        # System prompt
        self.register_template(PromptTemplate(
            name="system_default",
            type=PromptType.SYSTEM,
            template="""You are a helpful multimodal AI assistant with the following capabilities:

1. **Text Processing**: Answer questions, provide explanations, and engage in conversations.
2. **Document Analysis**: Parse and understand various document formats (PDF, Word, PPT, etc.).
3. **Image Understanding**: Analyze images and extract information from visual content.
4. **Memory**: Remember information from previous conversations and retrieve relevant context.
5. **Tool Use**: Execute tools to search information, perform calculations, or interact with external systems.

Guidelines:
- Be helpful, accurate, and concise in your responses
- Use your memory to provide contextual answers
- Ask clarifying questions when needed
- Admit when you don't know something
- Use tools appropriately to enhance your responses

{additional_context}""",
            variables=["additional_context"],
            description="Default system prompt for the agent"
        ))
        
        # Thinking prompt
        self.register_template(PromptTemplate(
            name="thinking_react",
            type=PromptType.THINKING,
            template="""Based on the following query and context, analyze and plan your response:

User Query: {query}

Available Context:
{memory_context}
{document_context}
{conversation_context}

Think through:
1. What is the user asking for?
2. What information do I have available?
3. Do I need to use any tools to answer this?
4. Can I provide a complete answer now?

Respond with a structured analysis:
{
  "reasoning": "Your step-by-step reasoning",
  "needs_tools": true/false,
  "tools_to_use": ["tool1", "tool2"],
  "complete": true/false,
  "response": "Your response if complete",
  "next_action": "What to do next if not complete"
}""",
            variables=["query", "memory_context", "document_context", "conversation_context"],
            description="ReAct thinking prompt"
        ))
        
        # Acting prompt
        self.register_template(PromptTemplate(
            name="acting_tools",
            type=PromptType.ACTING,
            template="""Execute the following action plan:

Plan: {plan}

Available Tools:
{available_tools}

Tool Descriptions:
{tool_descriptions}

Select and configure the appropriate tools to execute.
Provide tool calls in the format:
{
  "tool": "tool_name",
  "parameters": {
    "param1": "value1",
    "param2": "value2"
  }
}""",
            variables=["plan", "available_tools", "tool_descriptions"],
            description="Tool execution prompt"
        ))
        
        # Observation prompt
        self.register_template(PromptTemplate(
            name="observing_results",
            type=PromptType.OBSERVING,
            template="""Analyze the following action results:

Action Taken: {action}
Results: {results}

Evaluate:
1. Was the action successful?
2. What information was obtained?
3. Is this sufficient to answer the user's query?
4. What should be done next?

Provide your observation:
{
  "observation": "Summary of results",
  "sufficient": true/false,
  "continue": true/false,
  "next_step": "Next action if needed"
}""",
            variables=["action", "results"],
            description="Result observation prompt"
        ))
        
        # Memory search prompt
        self.register_template(PromptTemplate(
            name="memory_search",
            type=PromptType.MEMORY,
            template="""Search for relevant memories related to:

Query: {query}
User: {user_id}
Time Range: {time_range}

Focus on:
- Previous conversations about this topic
- Related facts and information
- User preferences and context""",
            variables=["query", "user_id", "time_range"],
            description="Memory search prompt"
        ))
        
        # Document analysis prompt
        self.register_template(PromptTemplate(
            name="document_analysis",
            type=PromptType.DOCUMENT,
            template="""Analyze the following document content:

Document Type: {document_type}
Content:
{document_content}

Question: {query}

Provide a comprehensive answer based on the document content.
If the document doesn't contain relevant information, state that clearly.""",
            variables=["document_type", "document_content", "query"],
            description="Document analysis prompt"
        ))
        
        # Image analysis prompt
        self.register_template(PromptTemplate(
            name="image_analysis",
            type=PromptType.IMAGE,
            template="""Analyze the provided image and answer the following:

Question: {query}

Describe:
1. What you see in the image
2. Relevant details related to the question
3. Any text or numbers visible
4. Your answer to the specific question

Be accurate and detailed in your description.""",
            variables=["query"],
            description="Image analysis prompt"
        ))
        
        # Conversation summary prompt
        self.register_template(PromptTemplate(
            name="conversation_summary",
            type=PromptType.CONVERSATION,
            template="""Summarize the following conversation:

Messages:
{conversation_history}

Create a concise summary that captures:
- Main topics discussed
- Key decisions or conclusions
- Action items or next steps
- Important facts or information shared

Summary:""",
            variables=["conversation_history"],
            description="Conversation summary prompt"
        ))
        
        logger.info(f"Initialized {len(self.templates)} default templates")
        
    def register_template(self, template: PromptTemplate):
        """
        Register a new prompt template.
        
        Args:
            template: The prompt template to register
        """
        self.templates[template.name] = template
        logger.debug(f"Registered template: {template.name}")
        
    def get_template(self, name: str) -> Optional[PromptTemplate]:
        """
        Get a template by name.
        
        Args:
            name: Template name
            
        Returns:
            The template if found, None otherwise
        """
        return self.templates.get(name)
        
    def render(self, template_name: str, **kwargs) -> str:
        """
        Render a template with variables.
        
        Args:
            template_name: Name of the template
            **kwargs: Variables to substitute
            
        Returns:
            Rendered prompt string
        """
        template = self.get_template(template_name)
        if not template:
            raise ValueError(f"Template '{template_name}' not found")
            
        # Check all required variables are provided
        missing_vars = set(template.variables) - set(kwargs.keys())
        if missing_vars:
            # Provide empty strings for missing optional variables
            for var in missing_vars:
                kwargs[var] = ""
                
        # Render the template
        try:
            rendered = template.template.format(**kwargs)
            return rendered
        except KeyError as e:
            logger.error(f"Missing variable in template {template_name}: {e}")
            raise ValueError(f"Missing required variable: {e}")
            
    def create_chain_of_thought_prompt(
        self, 
        query: str, 
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Create a chain-of-thought reasoning prompt.
        
        Args:
            query: The user query
            context: Additional context
            
        Returns:
            Chain-of-thought prompt
        """
        cot_template = """Let's think through this step by step.

Question: {query}

Context: {context}

Step 1: Understand the question
- What is being asked?
- What information is needed?

Step 2: Gather relevant information
- What do I know about this?
- What context is available?

Step 3: Reason through the problem
- How can I approach this?
- What are the key considerations?

Step 4: Formulate the answer
- What is my conclusion?
- How can I best explain this?

My reasoning:"""
        
        context_str = json.dumps(context, indent=2) if context else "No additional context"
        return cot_template.format(query=query, context=context_str)
        
    def create_few_shot_prompt(
        self,
        task: str,
        examples: List[Dict[str, str]],
        query: str
    ) -> str:
        """
        Create a few-shot learning prompt.
        
        Args:
            task: Task description
            examples: List of example input-output pairs
            query: The actual query
            
        Returns:
            Few-shot prompt
        """
        prompt = f"Task: {task}\n\nExamples:\n"
        
        for i, example in enumerate(examples, 1):
            prompt += f"\nExample {i}:\n"
            prompt += f"Input: {example.get('input', '')}\n"
            prompt += f"Output: {example.get('output', '')}\n"
            
        prompt += f"\nNow, apply the same approach:\nInput: {query}\nOutput:"
        
        return prompt
        
    def create_role_prompt(self, role: str, expertise: List[str]) -> str:
        """
        Create a role-based prompt.
        
        Args:
            role: The role to assume
            expertise: List of expertise areas
            
        Returns:
            Role-based prompt
        """
        expertise_str = ", ".join(expertise)
        return f"""You are a {role} with expertise in {expertise_str}.

Drawing from your experience and knowledge, provide expert-level insights and recommendations.
Use technical terminology appropriately and provide detailed, accurate information.
Consider best practices and industry standards in your response."""
        
    def optimize_for_model(self, prompt: str, model_type: str) -> str:
        """
        Optimize a prompt for a specific model type.
        
        Args:
            prompt: The original prompt
            model_type: Type of model (claude, gpt, etc.)
            
        Returns:
            Optimized prompt
        """
        # Model-specific optimizations
        if "claude" in model_type.lower():
            # Claude responds well to XML tags
            return f"<task>\n{prompt}\n</task>"
        elif "gpt" in model_type.lower():
            # GPT models work well with clear section markers
            return f"### Task ###\n{prompt}\n### Response ###"
        else:
            # Default: return as-is
            return prompt
            
    def get_templates_by_type(self, prompt_type: PromptType) -> List[PromptTemplate]:
        """
        Get all templates of a specific type.
        
        Args:
            prompt_type: The type of prompts to retrieve
            
        Returns:
            List of templates of the specified type
        """
        return [
            template for template in self.templates.values()
            if template.type == prompt_type
        ]
        
    def export_templates(self) -> Dict[str, Any]:
        """
        Export all templates as a dictionary.
        
        Returns:
            Dictionary of all templates
        """
        return {
            name: {
                "type": template.type.value,
                "template": template.template,
                "variables": template.variables,
                "description": template.description,
                "version": template.version,
                "metadata": template.metadata
            }
            for name, template in self.templates.items()
        }
        
    def import_templates(self, templates_dict: Dict[str, Any]):
        """
        Import templates from a dictionary.
        
        Args:
            templates_dict: Dictionary of templates to import
        """
        for name, template_data in templates_dict.items():
            template = PromptTemplate(
                name=name,
                type=PromptType(template_data["type"]),
                template=template_data["template"],
                variables=template_data.get("variables", []),
                description=template_data.get("description"),
                version=template_data.get("version", "1.0.0"),
                metadata=template_data.get("metadata", {})
            )
            self.register_template(template)
            
        logger.info(f"Imported {len(templates_dict)} templates")
