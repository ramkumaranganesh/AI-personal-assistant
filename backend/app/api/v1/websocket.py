"""
WebSocket endpoint for real-time updates.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from app.core.websocket import manager
from app.core.security import decode_token
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket, token: str = Query(...)):
    """
    WebSocket endpoint for real-time updates.

    Clients must provide a valid JWT token as a query parameter.

    Example:
        ws://localhost:8000/ws?token=<jwt_token>

    Args:
        websocket: WebSocket connection
        token: JWT access token
    """
    # Verify token
    payload = decode_token(token)

    if not payload:
        await websocket.close(code=1008, reason="Invalid token")
        return

    user_id = payload.get("sub")
    if not user_id:
        await websocket.close(code=1008, reason="Invalid token payload")
        return

    # Accept connection
    await manager.connect(websocket, user_id)

    try:
        # Send welcome message
        await manager.send_personal_message(
            {"type": "connected", "message": "Connected to AI Personal Assistant"},
            user_id
        )

        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()

            # Echo back for now (can add more handlers later)
            logger.info(f"Received message from user {user_id}: {data}")

            # Handle ping/pong for keepalive
            if data == "ping":
                await manager.send_personal_message(
                    {"type": "pong"},
                    user_id
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)
        logger.info(f"User {user_id} disconnected")

    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
        manager.disconnect(websocket, user_id)
