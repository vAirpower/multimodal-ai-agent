"""
Chat API routes for conversational interactions
"""

import logging
from typing import List
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse

from api.models import ChatRequest, ChatResponse, Message, MessageRole
from agents import MultimodalAgent

logger = logging.getLogger(__name__)

router = APIRouter()


def get_agent(request: Request) -> MultimodalAgent:
    """Dependency to get agent instance"""
    from api.app import agent_instance
    if not agent_instance:
        raise HTTPException(status_code=503, detail="Agent service not available")
    return agent_instance


@router.post("/")
async def chat(
    request: ChatRequest,
    req: Request,
    agent: MultimodalAgent = Depends(get_agent)
):
    """
    Chat endpoint for conversational AI interactions
    """
    try:
        # Get session ID
        session_id = request.session_id or getattr(req.state, 'session_id', None)
        
        # Format messages for agent
        conversation = []
        for msg in request.messages:
            conversation.append({
                "role": msg.role,
                "content": msg.content,
                "type": msg.type
            })
        
        # Process with agent using the run method
        if conversation and len(conversation) > 0:
            # Get the last user message
            user_message = conversation[-1]["content"]
        else:
            user_message = "Hello"
            
        # Use the agent's run method to process the message
        result = await agent.run(user_message)
        
        # Extract response content safely (AgentResponse has datetime objects)
        if hasattr(result, 'content'):
            # It's an AgentResponse object
            response_content = result.content
        elif isinstance(result, dict):
            response_content = result.get("response", result.get("content", str(result)))
        else:
            response_content = str(result)
        
        # Create response data manually to avoid datetime serialization issues
        response_data = {
            "message": {
                "role": "assistant",
                "content": response_content,
                "type": "text",
                "metadata": None,
                "timestamp": datetime.utcnow().isoformat()
            },
            "session_id": session_id,
            "finish_reason": "stop",
            "usage": {}
        }
        
        return JSONResponse(content=response_data)
        
    except Exception as e:
        logger.error(f"Chat request failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(
    request: ChatRequest,
    req: Request,
    agent: MultimodalAgent = Depends(get_agent)
):
    """
    Streaming chat endpoint
    """
    try:
        session_id = request.session_id or getattr(req.state, 'session_id', None)
        
        async def generate():
            async for chunk in agent.stream_response_async(
                messages=request.messages,
                session_id=session_id,
                temperature=request.temperature,
                model=request.model
            ):
                yield f"data: {chunk}\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
        
    except Exception as e:
        logger.error(f"Stream chat failed: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
