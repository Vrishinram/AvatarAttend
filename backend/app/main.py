"""
AvatarAttend — FastAPI Main Application Entry Point
Initializes CORS, API routers, WebSockets, background lifespan, and frame preview stream.
"""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.api.routes import router as api_router
from app.api.websocket import router as ws_router, ws_hub
from app.core.avatar_engine import avatar_engine
from app.core.virtual_devices import virtual_camera
from app.core.meeting_bot import meeting_bot
import asyncio
import io
from PIL import Image

# Setup logging
logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("avatarattend.main")

# Wire meeting state changes to WebSocket broadcast
def on_meeting_state(state: str, payload: dict):
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.create_task(ws_hub.broadcast("meeting_state", {"state": state, **payload}))
    except Exception:
        pass

meeting_bot.on_state_change = on_meeting_state


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handles startup and graceful shutdown."""
    logger.info("Initializing AvatarAttend Backend Engine...")
    yield
    logger.info("Shutting down AvatarAttend Backend Engine...")
    avatar_engine.stop()


app = FastAPI(
    title="AvatarAttend API",
    description="Autonomous AI Digital Twin Meeting Participant Platform",
    version="0.1.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API & WebSocket routers
app.include_router(api_router, prefix="/api")
app.include_router(ws_router)


@app.get("/")
async def root():
    return {
        "app": "AvatarAttend",
        "version": "0.1.0",
        "status": "ONLINE",
        "user_name": settings.USER_NAME,
        "bot_name": settings.BOT_NAME
    }


@app.get("/api/avatar/preview.jpg")
async def get_avatar_frame_preview():
    """Serves the latest rendered avatar frame as JPEG for frontend monitoring."""
    frame_rgb = virtual_camera.get_latest_frame()
    if frame_rgb is None:
        # Generate placeholder frame
        img = Image.new("RGB", (640, 360), (18, 24, 38))
    else:
        img = Image.fromarray(frame_rgb).resize((640, 360))

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=80)
    return Response(content=buf.getvalue(), media_type="image/jpeg")
