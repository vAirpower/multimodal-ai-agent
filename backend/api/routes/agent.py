"""
Agent API routes
"""

import time
import logging
from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Request

from api.models import AgentRequest, AgentResponse, AgentStatus
from agents import MultimodalAgent, AgentExecutor

logger = logging.getLogger(__name__)

router = APIRouter()


def get_agent(request: Request) -> MultimodalAgent:
    """Dependency to get agent instance"""
    from api.app import agent_instance
    if not agent_instance:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    return agent_instance


@router.post("/query", response_model=AgentResponse)
async def query_agent(
    request: AgentRequest,
    req: Request,
    agent: MultimodalAgent = Depends(get_agent)
):
    """
    Submit a query to the AI agent
    
    This endpoint processes user queries using the multimodal AI agent
    with support for text, images, and documents.
    """
    start_time = time.time()
    
    try:
        # Get session from request state
        session_id = request.session_id or getattr(req.state, 'session_id', None)
        
        # Create executor for this request
        executor = AgentExecutor(
            agent=agent,
            max_steps=request.max_steps,
            mode=request.mode
        )
        
        # Execute query
        result = await executor.execute_async(
            query=request.query,
            session_id=session_id,
            temperature=request.temperature,
            model=request.model,
            tools=request.tools
        )
        
        # Prepare response
        response = AgentResponse(
            session_id=session_id,
            status=AgentStatus.COMPLETE,
            response=result.get('response', ''),
            thinking=result.get('thinking'),
            actions=result.get('actions', []),
            sources=result.get('sources', []) if request.include_sources else [],
            metadata=result.get('metadata', {}),
            execution_time=time.time() - start_time,
            token_usage=result.get('token_usage', {})
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Agent query failed: {str(e)}", exc_info=True)
        
        return AgentResponse(
            session_id=request.session_id,
            status=AgentStatus.ERROR,
            response=f"An error occurred: {str(e)}",
            execution_time=time.time() - start_time
        )


@router.get("/status")
async def get_agent_status(
    agent: MultimodalAgent = Depends(get_agent)
):
    """Get current agent status"""
    return {
        "status": "active",
        "capabilities": agent.capabilities if hasattr(agent, 'capabilities') else [],
        "available_tools": agent.list_tools() if hasattr(agent, 'list_tools') else [],
        "models": agent.llm_manager.list_providers() if hasattr(agent, 'llm_manager') else []
    }


@router.post("/reset/{session_id}")
async def reset_session(
    session_id: str,
    agent: MultimodalAgent = Depends(get_agent)
):
    """Reset a specific session"""
    try:
        # Reset session context
        if hasattr(agent, 'reset_session'):
            agent.reset_session(session_id)
        
        return {
            "status": "success",
            "message": f"Session {session_id} has been reset"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to reset session: {str(e)}"
        )


@router.get("/sessions/{session_id}")
async def get_session_info(
    session_id: str,
    agent: MultimodalAgent = Depends(get_agent)
):
    """Get information about a specific session"""
    try:
        if hasattr(agent, 'get_session_info'):
            session_info = agent.get_session_info(session_id)
            if not session_info:
                raise HTTPException(
                    status_code=404,
                    detail=f"Session {session_id} not found"
                )
            return session_info
        else:
            return {
                "session_id": session_id,
                "status": "unknown"
            }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get session info: {str(e)}"
        )


@router.delete("/sessions/{session_id}")
async def delete_session(
    session_id: str,
    agent: MultimodalAgent = Depends(get_agent)
):
    """Delete a specific session"""
    try:
        if hasattr(agent, 'delete_session'):
            agent.delete_session(session_id)
        
        return {
            "status": "success",
            "message": f"Session {session_id} has been deleted"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete session: {str(e)}"
        )


@router.post("/model/select")
async def set_model_selection(
    model_data: Dict[str, Any],
    agent: MultimodalAgent = Depends(get_agent)
):
    """Set the selected AI model for the agent"""
    try:
        model_id = model_data.get("model")  # Changed from "model_id" to "model"
        if not model_id:
            raise HTTPException(
                status_code=400,
                detail="model is required"
            )
        
        # Validate the model exists in Anthropic provider
        valid_models = [
            'claude-3-5-sonnet-20240620',
            'claude-3-opus-20240229',
            'claude-3-sonnet-20240229',
            'claude-3-haiku-20240307',
            'claude-2.1',
            'claude-instant-1.2'
        ]
        
        if model_id not in valid_models:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid model_id. Must be one of: {valid_models}"
            )
        
        # Update agent's current model using the provider manager
        if hasattr(agent, 'llm_manager'):
            # Set the current model - we'll use the current provider and just change the model
            current_provider = agent.llm_manager.current_provider
            if current_provider:
                agent.llm_manager.set_provider(current_provider, model_id)
            else:
                # Set the current model directly if no provider switching needed
                agent.llm_manager.current_model = model_id
        
        return {
            "status": "success",
            "message": f"Model set to {model_id}",
            "selected_model": model_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error setting model: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to set model: {str(e)}"
        )


@router.get("/model/current")
async def get_current_model(
    agent: MultimodalAgent = Depends(get_agent)
):
    """Get the currently selected AI model"""
    try:
        # Return current model from the agent
        current_model = 'claude-3-5-sonnet-20240620'  # Default fallback
        
        if hasattr(agent, 'llm_manager'):
            # Get the current model from the provider manager
            if hasattr(agent.llm_manager, 'current_model') and agent.llm_manager.current_model:
                current_model = agent.llm_manager.current_model
        
        return {
            "status": "success",
            "current_model": current_model,
            "available_models": [
                {
                    "id": "claude-3-5-sonnet-20240620",
                    "name": "Claude 3.5 Sonnet",
                    "description": "Most capable model with 200k context window"
                },
                {
                    "id": "claude-3-opus-20240229",
                    "name": "Claude 3 Opus", 
                    "description": "Most capable Claude 3 model"
                },
                {
                    "id": "claude-3-sonnet-20240229",
                    "name": "Claude 3 Sonnet",
                    "description": "Balanced model for most tasks"
                },
                {
                    "id": "claude-3-haiku-20240307",
                    "name": "Claude 3 Haiku",
                    "description": "Fast and efficient model"
                },
                {
                    "id": "claude-2.1",
                    "name": "Claude 2.1",
                    "description": "Previous generation model"
                },
                {
                    "id": "claude-instant-1.2",
                    "name": "Claude Instant 1.2",
                    "description": "Fast, affordable model"
                }
            ]
        }
        
    except Exception as e:
        logger.error(f"Error getting current model: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get current model: {str(e)}"
        )
