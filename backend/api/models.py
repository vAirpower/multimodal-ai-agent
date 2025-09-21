"""
Pydantic models for API request/response validation
"""

from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum
import uuid


class MessageRole(str, Enum):
    """Message role types"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class MessageType(str, Enum):
    """Message content types"""
    TEXT = "text"
    IMAGE = "image"
    DOCUMENT = "document"
    AUDIO = "audio"
    VIDEO = "video"


class ExecutionMode(str, Enum):
    """Agent execution modes"""
    SINGLE = "single"
    MULTI_STEP = "multi_step"
    CONTINUOUS = "continuous"


class AgentStatus(str, Enum):
    """Agent status types"""
    IDLE = "idle"
    THINKING = "thinking"
    ACTING = "acting"
    OBSERVING = "observing"
    COMPLETE = "complete"
    ERROR = "error"


class Message(BaseModel):
    """Chat message model"""
    role: MessageRole
    content: str
    type: MessageType = MessageType.TEXT
    metadata: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AgentRequest(BaseModel):
    """Agent query request model"""
    query: str = Field(..., min_length=1, description="User query")
    session_id: Optional[str] = Field(None, description="Session ID for context")
    mode: ExecutionMode = ExecutionMode.SINGLE
    max_steps: int = Field(10, ge=1, le=50, description="Maximum execution steps")
    include_sources: bool = Field(True, description="Include source references")
    temperature: float = Field(0.7, ge=0, le=2, description="LLM temperature")
    model: Optional[str] = Field(None, description="Specific model to use")
    tools: Optional[List[str]] = Field(None, description="Specific tools to enable")
    
    @validator('session_id', always=True)
    def set_session_id(cls, v):
        return v or str(uuid.uuid4())


class AgentResponse(BaseModel):
    """Agent query response model"""
    session_id: str
    status: AgentStatus
    response: str
    thinking: Optional[str] = None
    actions: List[Dict[str, Any]] = []
    sources: List[Dict[str, Any]] = []
    metadata: Dict[str, Any] = {}
    execution_time: float = 0.0
    token_usage: Dict[str, int] = {}
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class DocumentUploadRequest(BaseModel):
    """Document upload request model"""
    filename: str
    content_type: str
    metadata: Optional[Dict[str, Any]] = None
    chunk_size: int = Field(500, ge=100, le=2000)
    chunk_overlap: int = Field(50, ge=0, le=500)


class DocumentUploadResponse(BaseModel):
    """Document upload response model"""
    document_id: str
    filename: str
    status: str
    chunks_created: int
    processing_time: float
    metadata: Dict[str, Any] = {}


class MemorySearchRequest(BaseModel):
    """Memory search request model"""
    query: str
    user_id: Optional[str] = None
    limit: int = Field(10, ge=1, le=100)
    include_metadata: bool = True


class MemorySearchResponse(BaseModel):
    """Memory search response model"""
    results: List[Dict[str, Any]]
    total_count: int
    query_time: float


class MemoryAddRequest(BaseModel):
    """Add memory request model"""
    content: str
    user_id: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    tags: Optional[List[str]] = None


class MemoryAddResponse(BaseModel):
    """Add memory response model"""
    memory_id: str
    status: str
    timestamp: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ChatRequest(BaseModel):
    """Chat request model for conversations"""
    messages: List[Message]
    session_id: Optional[str] = None
    stream: bool = False
    max_tokens: Optional[int] = Field(None, ge=1, le=4000)
    temperature: float = Field(0.7, ge=0, le=2)
    model: Optional[str] = None


class ChatResponse(BaseModel):
    """Chat response model"""
    message: Message
    session_id: str
    finish_reason: str
    usage: Dict[str, int] = {}


class ToolCallRequest(BaseModel):
    """Tool execution request"""
    tool_name: str
    parameters: Dict[str, Any]
    session_id: Optional[str] = None


class ToolCallResponse(BaseModel):
    """Tool execution response"""
    tool_name: str
    result: Any
    execution_time: float
    success: bool
    error: Optional[str] = None


class SessionInfo(BaseModel):
    """Session information model"""
    session_id: str
    created_at: datetime
    last_active: datetime
    message_count: int
    context_size: int
    metadata: Dict[str, Any] = {}
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class HealthCheckResponse(BaseModel):
    """Health check response model"""
    status: str
    version: str
    uptime: float
    services: Dict[str, bool]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    status_code: int
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    request_id: Optional[str] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class WebSocketMessage(BaseModel):
    """WebSocket message model"""
    type: str  # 'query', 'response', 'status', 'error', 'heartbeat'
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class AuthRequest(BaseModel):
    """Authentication request model"""
    email: str = Field(..., min_length=5, max_length=100)
    password: str = Field(..., min_length=6)  # Relaxed to 6 chars to match frontend validation


class AuthResponse(BaseModel):
    """Authentication response model"""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None


class UserProfile(BaseModel):
    """User profile model"""
    user_id: str
    username: str
    email: Optional[str] = None
    created_at: datetime
    preferences: Dict[str, Any] = {}
    quota: Dict[str, int] = {}
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


# Model collections for easier import
request_models = [
    AgentRequest,
    DocumentUploadRequest,
    MemorySearchRequest,
    MemoryAddRequest,
    ChatRequest,
    ToolCallRequest,
    AuthRequest
]

response_models = [
    AgentResponse,
    DocumentUploadResponse,
    MemorySearchResponse,
    MemoryAddResponse,
    ChatResponse,
    ToolCallResponse,
    AuthResponse,
    HealthCheckResponse,
    ErrorResponse
]
