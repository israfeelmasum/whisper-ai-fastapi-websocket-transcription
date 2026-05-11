"""
REST API endpoints for model management.
"""
import logging
from typing import Optional

from fastapi import APIRouter, HTTPException, Header, BackgroundTasks
from pydantic import BaseModel

from app.config import settings, WHISPER_MODELS
from app.services.model_manager import model_manager, ModelStatus

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/models", tags=["models"])


class DownloadModelRequest(BaseModel):
    """Request to download a model."""
    model: str


class SetDefaultModelRequest(BaseModel):
    """Request to set the default model."""
    model: str


class ModelResponse(BaseModel):
    """Response containing model information."""
    name: str
    status: str
    size_mb: int
    description: str
    is_downloaded: bool
    download_progress: float = 0.0
    error_message: Optional[str] = None


class ModelsListResponse(BaseModel):
    """Response containing list of all models."""
    models: dict[str, dict]
    default_model: str
    disk_usage: dict


def verify_manager_secret(x_manager_secret: Optional[str] = Header(None)) -> None:
    """Verify the model manager secret key."""
    if x_manager_secret != settings.model_manager_secret:
        raise HTTPException(
            status_code=403,
            detail="Invalid or missing model manager secret key"
        )


@router.get("", response_model=ModelsListResponse)
async def list_models():
    """
    List all known Whisper models with their status.
    This endpoint is public and doesn't require authentication.
    """
    models = model_manager.list_models()
    disk_usage = model_manager.get_disk_usage()

    return ModelsListResponse(
        models=models,
        default_model=model_manager.get_default_model(),
        disk_usage=disk_usage,
    )


@router.get("/{model_name}")
async def get_model(model_name: str):
    """Get information about a specific model."""
    if model_name not in WHISPER_MODELS:
        raise HTTPException(status_code=404, detail=f"Unknown model: {model_name}")

    info = model_manager.get_model_info(model_name)
    if info is None:
        raise HTTPException(status_code=404, detail=f"Model not found: {model_name}")

    return info.to_dict()


@router.post("/download")
async def download_model(
    request: DownloadModelRequest,
    background_tasks: BackgroundTasks,
    x_manager_secret: Optional[str] = Header(None),
):
    """
    Download a Whisper model.
    Requires the model manager secret key.
    """
    verify_manager_secret(x_manager_secret)

    model_name = request.model
    if model_name not in WHISPER_MODELS:
        raise HTTPException(status_code=400, detail=f"Unknown model: {model_name}")

    if model_manager.is_model_downloaded(model_name):
        return {
            "status": "already_downloaded",
            "message": f"Model {model_name} is already downloaded",
        }

    # Check if already downloading
    info = model_manager.get_model_info(model_name)
    if info and info.status == ModelStatus.DOWNLOADING:
        return {
            "status": "downloading",
            "message": f"Model {model_name} is already being downloaded",
            "progress": info.download_progress,
        }

    # Start download in background
    async def do_download():
        success = await model_manager.download_model(model_name)
        if success:
            logger.info(f"Model {model_name} download completed")
        else:
            logger.error(f"Model {model_name} download failed")

    background_tasks.add_task(do_download)

    return {
        "status": "started",
        "message": f"Started downloading model {model_name}",
        "model": model_name,
        "size_mb": WHISPER_MODELS[model_name]["size_mb"],
    }


@router.delete("/{model_name}")
async def delete_model(
    model_name: str,
    x_manager_secret: Optional[str] = Header(None),
):
    """
    Delete a downloaded model.
    Requires the model manager secret key.
    """
    verify_manager_secret(x_manager_secret)

    if model_name not in WHISPER_MODELS:
        raise HTTPException(status_code=400, detail=f"Unknown model: {model_name}")

    if not model_manager.is_model_downloaded(model_name):
        raise HTTPException(
            status_code=404,
            detail=f"Model {model_name} is not downloaded"
        )

    # Don't allow deleting the default model
    if model_name == model_manager.get_default_model():
        raise HTTPException(
            status_code=400,
            detail=f"Cannot delete the default model. Set a different default first."
        )

    success = model_manager.delete_model(model_name)
    if not success:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete model {model_name}"
        )

    return {
        "status": "deleted",
        "message": f"Model {model_name} has been deleted",
    }


@router.post("/default")
async def set_default_model(
    request: SetDefaultModelRequest,
    x_manager_secret: Optional[str] = Header(None),
):
    """
    Set the default model for transcription.
    Requires the model manager secret key.
    """
    verify_manager_secret(x_manager_secret)

    model_name = request.model
    if model_name not in WHISPER_MODELS:
        raise HTTPException(status_code=400, detail=f"Unknown model: {model_name}")

    if not model_manager.is_model_downloaded(model_name):
        raise HTTPException(
            status_code=400,
            detail=f"Model {model_name} is not downloaded. Download it first."
        )

    success = model_manager.set_default_model(model_name)
    if not success:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to set default model to {model_name}"
        )

    return {
        "status": "success",
        "message": f"Default model set to {model_name}",
        "default_model": model_name,
    }


@router.post("/{model_name}/unload")
async def unload_model(
    model_name: str,
    x_manager_secret: Optional[str] = Header(None),
):
    """
    Unload a model from memory cache.
    Requires the model manager secret key.
    """
    verify_manager_secret(x_manager_secret)

    if model_name not in WHISPER_MODELS:
        raise HTTPException(status_code=400, detail=f"Unknown model: {model_name}")

    success = model_manager.unload_model(model_name)

    return {
        "status": "success" if success else "not_loaded",
        "message": f"Model {model_name} {'unloaded from cache' if success else 'was not in cache'}",
    }


@router.get("/cache/status")
async def get_cache_status():
    """Get status of models in memory cache."""
    return {
        "cached_models": model_manager.get_cache_status(),
        "disk_usage": model_manager.get_disk_usage(),
    }
