"""
Main FastAPI application
"""

import os
import time
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any

from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import uvicorn
import socketio

from .models import HealthCheckResponse, ErrorResponse
from .middleware import (
    RequestIDMiddleware,
    LoggingMiddleware,
    RateLimitMiddleware,
    AuthenticationMiddleware
)
from agents import MultimodalAgent
from agents.base_agent import AgentConfig
from database import ChromaDBManager
from ingestion import DocumentIngestionManager
# from memory import Mem0MemoryManager  # Disabled due to ChromaDB conflicts
from llm import LLMProviderManager

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode='asgi',
    cors_allowed_origins=os.getenv('CORS_ORIGINS', '*').split(','),
    logger=True,
    engineio_logger=True
)

# Global instances
agent_instance = None
db_manager = None
memory_manager = None
llm_manager = None
start_time = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager for startup and shutdown events
    """
    global agent_instance, db_manager, memory_manager, llm_manager, start_time
    
    # Startup
    logger.info("Starting Multimodal AI Agent API...")
    start_time = time.time()
    
    try:
        # Initialize database manager
        db_manager = ChromaDBManager(
            persist_path=os.getenv('CHROMADB_PATH', './data/chromadb')
        )
        
        # Mem0 is disabled due to ChromaDB conflicts
        # Will use alternative memory management in future iteration
        logger.info("Mem0 memory manager disabled - using simplified memory management")
        memory_manager = None
        
        # Initialize LLM provider manager
        llm_manager = LLMProviderManager()
        
        # Initialize ingestion manager with config
        from ingestion.ingestion_manager import IngestionConfig
        ingestion_config = IngestionConfig(
            collection_name="documents",
            persistence_directory="./data/chromadb"
        )
        ingestion_manager = DocumentIngestionManager(config=ingestion_config)
        
        # Create agent config
        agent_config = AgentConfig(
            name="MultimodalAgent",
            model=os.getenv("DEFAULT_MODEL", "claude-3-sonnet-20240229"),
            temperature=float(os.getenv("DEFAULT_TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("DEFAULT_MAX_TOKENS", "2048")),
            enable_memory=False,  # Disabled since Mem0 is not working
            enable_tools=True
        )
        
        # Initialize agent with correct parameters
        agent_instance = MultimodalAgent(
            config=agent_config,
            llm_manager=llm_manager,
            memory_manager=memory_manager,
            ingestion_manager=ingestion_manager,
            vector_store=db_manager
        )
        
        logger.info("All services initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Multimodal AI Agent API...")
    
    # Cleanup resources
    if db_manager:
        db_manager.close()
    if memory_manager:
        memory_manager.close()
    
    logger.info("Shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Multimodal AI Agent API",
    description="API for multimodal AI agent with text, image, and document processing capabilities",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv('CORS_ORIGINS', '*').split(','),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Request-ID", "X-Process-Time"]
)

# Add trusted host middleware for security
if os.getenv('TRUSTED_HOSTS'):
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=os.getenv('TRUSTED_HOSTS').split(',')
    )

# Add custom middleware
app.add_middleware(RequestIDMiddleware)
app.add_middleware(LoggingMiddleware)

# Add rate limiting if configured
if os.getenv('ENABLE_RATE_LIMIT', 'false').lower() == 'true':
    app.add_middleware(
        RateLimitMiddleware,
        calls=int(os.getenv('RATE_LIMIT_CALLS', '100')),
        period=int(os.getenv('RATE_LIMIT_PERIOD', '60'))
    )

# Add authentication if configured
if os.getenv('ENABLE_AUTH', 'false').lower() == 'true':
    app.add_middleware(AuthenticationMiddleware)


# Exception handlers
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors"""
    error_response = ErrorResponse(
        error="Validation Error",
        detail=str(exc),
        status_code=422,
        request_id=request.state.request_id if hasattr(request.state, 'request_id') else None
    )
    # Use model_dump with mode='json' to properly serialize datetime
    return JSONResponse(
        status_code=422,
        content=error_response.model_dump(mode='json')
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle HTTP exceptions"""
    error_response = ErrorResponse(
        error=exc.detail,
        status_code=exc.status_code,
        request_id=request.state.request_id if hasattr(request.state, 'request_id') else None
    )
    # Use model_dump with mode='json' to properly serialize datetime
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump(mode='json')
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    error_response = ErrorResponse(
        error="Internal Server Error",
        detail=str(exc) if os.getenv('DEBUG', 'false').lower() == 'true' else None,
        status_code=500,
        request_id=request.state.request_id if hasattr(request.state, 'request_id') else None
    )
    # Use model_dump with mode='json' to properly serialize datetime
    return JSONResponse(
        status_code=500,
        content=error_response.model_dump(mode='json')
    )


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """Root endpoint"""
    return {
        "name": "Multimodal AI Agent API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "health": "/health"
    }


# Health check endpoint
@app.get("/health", response_model=HealthCheckResponse, tags=["monitoring"])
async def health_check():
    """Health check endpoint"""
    global start_time
    
    services = {
        "agent": agent_instance is not None,
        "database": db_manager is not None,  # ChromaDB doesn't have is_connected()
        "memory": False,  # Mem0 disabled, reporting False for now
        "llm": llm_manager is not None and len(llm_manager.list_providers()) > 0
    }
    
    return HealthCheckResponse(
        status="healthy" if all([services["agent"], services["database"], services["llm"]]) else "degraded",
        version="1.0.0",
        uptime=time.time() - start_time if start_time else 0,
        services=services
    )


# Import and register routers
from .routes import (
    agent_router,
    chat_router,
    document_router,
    memory_router,
    tool_router,
    auth_router,
    websocket_router
)

# Register routers with prefixes
app.include_router(agent_router, prefix="/api/v1/agent", tags=["agent"])
app.include_router(chat_router, prefix="/api/v1/chat", tags=["chat"])
app.include_router(document_router, prefix="/api/v1/documents", tags=["documents"])
app.include_router(memory_router, prefix="/api/v1/memory", tags=["memory"])
app.include_router(tool_router, prefix="/api/v1/tools", tags=["tools"])
app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(websocket_router, prefix="/ws", tags=["websocket"])


# Socket.IO event handlers
@sio.event
async def connect(sid, environ, auth):
    """Handle Socket.IO connection"""
    logger.info(f"Socket.IO client connected: {sid}")
    await sio.emit('connected', {'message': 'Connected to server'}, room=sid)
    return True


@sio.event
async def disconnect(sid):
    """Handle Socket.IO disconnection"""
    logger.info(f"Socket.IO client disconnected: {sid}")


@sio.event
async def message(sid, data):
    """Handle incoming messages from Socket.IO client"""
    logger.info(f"Message from {sid}: {data}")
    
    # Get the global agent instance
    global agent_instance
    
    if not agent_instance:
        await sio.emit('error', {'error': 'Agent not initialized'}, room=sid)
        return
    
    try:
        # Process the message with the agent
        response = await agent_instance.process_message(data.get('content', ''))
        
        # Send response back to client
        await sio.emit('agent_response', {
            'content': response.content,
            'type': 'text',
            'timestamp': time.time()
        }, room=sid)
    except Exception as e:
        logger.error(f"Error processing message: {str(e)}")
        await sio.emit('error', {'error': str(e)}, room=sid)


@sio.event
async def chat(sid, data):
    """Handle chat messages specifically"""
    logger.info(f"Chat message from {sid}: {data}")
    
    global agent_instance
    
    if not agent_instance:
        await sio.emit('error', {'error': 'Agent not initialized'}, room=sid)
        return
    
    try:
        message_content = data.get('content', '')
        conversation_id = data.get('conversation_id', 'default')
        attachments = data.get('attachments', [])
        
        logger.info(f"Processing chat message: {message_content}")
        
        # Process the message with the agent
        response = await agent_instance.process_message(message_content)
        
        # Send response back to client
        await sio.emit('agent_response', {
            'content': response.content if hasattr(response, 'content') else str(response),
            'type': 'text',
            'timestamp': time.time(),
            'conversation_id': conversation_id
        }, room=sid)
        
    except Exception as e:
        logger.error(f"Error processing chat message: {str(e)}")
        await sio.emit('error', {
            'error': str(e),
            'timestamp': time.time()
        }, room=sid)


# Create combined ASGI app with Socket.IO
socket_app = socketio.ASGIApp(
    sio,
    app,
    socketio_path='socket.io'
)


def run_server(host: str = "0.0.0.0", port: int = 8000, reload: bool = False):
    """Run the FastAPI server with Socket.IO support"""
    uvicorn.run(
        "backend.api.app:socket_app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )


if __name__ == "__main__":
    # Run server directly
    run_server(
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", "8000")),
        reload=os.getenv("DEBUG", "false").lower() == "true"
    )
