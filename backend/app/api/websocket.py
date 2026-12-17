"""
AvatarAttend — WebSocket Live Duplex Channel
Pushes real-time transcripts, AI draft approvals, avatar telemetry, and audio status to frontend.
"""

import asyncio
import json
import logging
from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from app.mock_meeting.simulator import mock_simulator

logger = logging.getLogger("avatarattend.websocket")
router = APIRouter()


class WebSocketHub:
    """Manages connected frontend clients and broadcasts real-time meeting events."""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"Frontend client connected to live WebSocket. Active clients: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"Frontend client disconnected. Remaining clients: {len(self.active_connections)}")

    async def broadcast(self, event_type: str, data: dict):
        """Broadcasts event payload to all active browser sessions."""
        if not self.active_connections:
            return

        message = json.dumps({"type": event_type, "data": data})
        stale = set()
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                stale.add(connection)

        for s in stale:
            self.disconnect(s)


ws_hub = WebSocketHub()


@router.websocket("/ws/live")
async def websocket_live_endpoint(websocket: WebSocket):
    """Duplex WebSocket endpoint for dashboard live view and approval interaction."""
    await ws_hub.connect(websocket)

    try:
        while True:
            raw_text = await websocket.receive_text()
            try:
                msg = json.loads(raw_text)
                action = msg.get("action")

                if action == "run_mock_scenario":
                    scenario_id = msg.get("scenario_id", "sprint_planning")
                    # Run mock simulator with live broadcasting
                    asyncio.create_task(
                        mock_simulator.run_scenario(
                            scenario_id=scenario_id,
                            on_event_callback=lambda evt: asyncio.create_task(
                                ws_hub.broadcast(evt["type"], evt["data"])
                            )
                        )
                    )

                elif action == "approve_utterance":
                    await ws_hub.broadcast("utterance_approved", {
                        "text": msg.get("text"),
                        "approved_by_user": True
                    })

                elif action == "reject_utterance":
                    await ws_hub.broadcast("utterance_rejected", {
                        "rejected": True
                    })

            except json.JSONDecodeError:
                pass

    except WebSocketDisconnect:
        ws_hub.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket unhandled error: {e}")
        ws_hub.disconnect(websocket)
