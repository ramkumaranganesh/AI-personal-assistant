"""
WebSocket manager for real-time updates.
Handles WebSocket connections and broadcasting updates to clients.
"""

from typing import Dict, List
from fastapi import WebSocket
from uuid import UUID
import json
import logging

logger = logging.getLogger(__name__)


class ConnectionManager:
    """
    Manages WebSocket connections for real-time updates.

    Connections are organized by user_id to enable targeted broadcasts.
    """

    def __init__(self):
        # Store active connections: {user_id: [WebSocket, ...]}
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: UUID):
        """
        Accept and register a new WebSocket connection.

        Args:
            websocket: The WebSocket connection
            user_id: User ID for this connection
        """
        await websocket.accept()
        user_id_str = str(user_id)

        if user_id_str not in self.active_connections:
            self.active_connections[user_id_str] = []

        self.active_connections[user_id_str].append(websocket)
        logger.info(f"WebSocket connected for user {user_id_str}")

    def disconnect(self, websocket: WebSocket, user_id: UUID):
        """
        Remove a WebSocket connection.

        Args:
            websocket: The WebSocket connection
            user_id: User ID for this connection
        """
        user_id_str = str(user_id)

        if user_id_str in self.active_connections:
            self.active_connections[user_id_str].remove(websocket)

            # Clean up empty lists
            if not self.active_connections[user_id_str]:
                del self.active_connections[user_id_str]

        logger.info(f"WebSocket disconnected for user {user_id_str}")

    async def send_personal_message(self, message: dict, user_id: UUID):
        """
        Send a message to all connections for a specific user.

        Args:
            message: The message dict to send
            user_id: Target user ID
        """
        user_id_str = str(user_id)

        if user_id_str in self.active_connections:
            message_json = json.dumps(message)

            for connection in self.active_connections[user_id_str]:
                try:
                    await connection.send_text(message_json)
                except Exception as e:
                    logger.error(f"Failed to send message to user {user_id_str}: {e}")

    async def broadcast(self, message: dict):
        """
        Broadcast a message to all connected clients.

        Args:
            message: The message dict to broadcast
        """
        message_json = json.dumps(message)

        for user_id, connections in self.active_connections.items():
            for connection in connections:
                try:
                    await connection.send_text(message_json)
                except Exception as e:
                    logger.error(f"Failed to broadcast to user {user_id}: {e}")

    async def notify_task_update(self, user_id: UUID, action: str, task_data: dict):
        """
        Send a task update notification to a user.

        Args:
            user_id: User ID to notify
            action: Action type (created, updated, deleted, completed)
            task_data: Task data
        """
        message = {
            "type": "task_update",
            "action": action,
            "data": task_data
        }

        await self.send_personal_message(message, user_id)

    async def notify_reminder(self, user_id: UUID, task_data: dict):
        """
        Send a reminder notification to a user.

        Args:
            user_id: User ID to notify
            task_data: Task data
        """
        message = {
            "type": "reminder",
            "data": task_data
        }

        await self.send_personal_message(message, user_id)


# Global connection manager instance
manager = ConnectionManager()
