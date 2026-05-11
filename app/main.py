"""
Main FastAPI application for Live Transcription API.
"""
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.api.health import router as health_router
from app.api.models import router as models_router
from app.api.sessions import router as sessions_router
from app.api.transcripts import router as transcripts_router
from app.web.routes import router as web_router
from app.ws.transcribe import ws_handler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler(settings.logs_dir / "app.log"),
    ]
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    logger.info("Starting Live Transcription API...")
    logger.info(f"Device: {settings.get_device()}")
    logger.info(f"Models directory: {settings.models_download_root}")
    logger.info(f"Default model: {settings.default_whisper_model}")

    # Pre-load default model if downloaded
    from app.services.model_manager import model_manager
    if model_manager.is_model_downloaded(settings.default_whisper_model):
        logger.info(f"Pre-loading default model: {settings.default_whisper_model}")
        model_manager.get_model(settings.default_whisper_model)

    yield

    logger.info("Shutting down Live Transcription API...")


# Create FastAPI application
app = FastAPI(
    title="Live Transcription API",
    description="Real-time speech transcription using faster-whisper",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(models_router)
app.include_router(sessions_router)
app.include_router(transcripts_router)
app.include_router(web_router)


# WebSocket endpoint
@app.websocket("/ws/transcribe")
async def websocket_transcribe(websocket: WebSocket):
    """WebSocket endpoint for live transcription."""
    await ws_handler.handle_connection(websocket)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
