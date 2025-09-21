"""
WebSocket API routes for real-time communication
"""

import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api.models import WebSocketMessage

logger = logging.getLogger(__name__)
router = APIRouter()

# Active connections
active_connections: list[WebSocket] = []


@router.websocket("/agent")
async def websocket_agent(websocket: WebSocket):
    """WebSocket endpoint for real-time agent interaction"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message = json.loads(data)
            
            # Process message
            response = WebSocketMessage(
                type="response",
                data={"echo": message, "status": "received"}
            )
            
            # Send response
            await websocket.send_json(response.dict())
            
    except WebSocketDisconnect:
        active_connections.remove(websocket)
        logger.info("WebSocket disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        if websocket in active_connections:
            active_connections.remove(websocket)
