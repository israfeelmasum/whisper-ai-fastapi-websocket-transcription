"""
Health check endpoint.
"""
import logging
from datetime import datetime

from fastapi import APIRouter

from app.config import settings
from app.services.model_manager import model_manager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])


@router.get("/health")
async def health_check():
    """
    Health check endpoint.
    Returns system status and available models.
    """
    device = settings.get_device()

    # Check GPU availability
    gpu_available = False
    gpu_info = None
    try:
        import torch
        if torch.cuda.is_available():
            gpu_available = True
            gpu_info = {
                "device_count": torch.cuda.device_count(),
                "device_name": torch.cuda.get_device_name(0) if torch.cuda.device_count() > 0 else None,
            }
    except ImportError:
        pass

    downloaded_models = model_manager.get_downloaded_models()
    default_model = model_manager.get_default_model()

    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "device": device,
        "gpu_available": gpu_available,
        "gpu_info": gpu_info,
        "default_model": default_model,
        "downloaded_models": downloaded_models,
        "cached_models": list(model_manager.get_cache_status().keys()),
    }
