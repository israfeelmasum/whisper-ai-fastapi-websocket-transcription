"""
Model management service for faster-whisper models.
Handles model loading, caching, downloading, and deletion.
"""
import asyncio
import logging
import os
import shutil
from pathlib import Path
from threading import Lock
from typing import Dict, Optional, Any
from enum import Enum

from faster_whisper import WhisperModel

from app.config import settings, WHISPER_MODELS

logger = logging.getLogger(__name__)


class ModelStatus(str, Enum):
    """Status of a model."""
    READY = "ready"
    DOWNLOADING = "downloading"
    NOT_DOWNLOADED = "not_downloaded"
    ERROR = "error"


class ModelInfo:
    """Information about a Whisper model."""

    def __init__(self, name: str):
        self.name = name
        self.status: ModelStatus = ModelStatus.NOT_DOWNLOADED
        self.download_progress: float = 0.0
        self.error_message: Optional[str] = None
        self.size_mb: int = WHISPER_MODELS.get(name, {}).get("size_mb", 0)
        self.description: str = WHISPER_MODELS.get(name, {}).get("description", "")

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary representation."""
        return {
            "name": self.name,
            "status": self.status.value,
            "download_progress": self.download_progress,
            "error_message": self.error_message,
            "size_mb": self.size_mb,
            "description": self.description,
            "is_downloaded": self.status == ModelStatus.READY,
        }


class ModelManager:
    """
    Manages Whisper models: loading, caching, downloading, and deletion.
    Thread-safe singleton pattern for model caching.
    """

    _instance: Optional["ModelManager"] = None
    _lock = Lock()

    def __new__(cls) -> "ModelManager":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self._model_cache: Dict[str, WhisperModel] = {}
        self._model_lock = Lock()
        self._download_lock = asyncio.Lock()
        self._models_info: Dict[str, ModelInfo] = {}
        self._default_model: str = settings.default_whisper_model
        self._download_root = settings.models_download_root

        # Initialize model info for all known models
        for model_name in WHISPER_MODELS:
            self._models_info[model_name] = ModelInfo(model_name)

        # Check which models are already downloaded
        self._scan_downloaded_models()

        self._initialized = True
        logger.info(f"ModelManager initialized. Download root: {self._download_root}")

    def _get_model_path(self, model_name: str) -> Path:
        """Get the path where a model would be stored."""
        return self._download_root / f"models--Systran--faster-whisper-{model_name}"

    def _scan_downloaded_models(self) -> None:
        """Scan the download directory to find already downloaded models."""
        for model_name in WHISPER_MODELS:
            model_path = self._get_model_path(model_name)
            if model_path.exists():
                self._models_info[model_name].status = ModelStatus.READY
                logger.info(f"Found downloaded model: {model_name}")

    def get_model_info(self, model_name: str) -> Optional[ModelInfo]:
        """Get information about a specific model."""
        return self._models_info.get(model_name)

    def list_models(self) -> Dict[str, Dict[str, Any]]:
        """List all known models with their status."""
        result = {}
        for name, info in self._models_info.items():
            # Re-check if model exists on disk
            if self._get_model_path(name).exists():
                info.status = ModelStatus.READY
            elif info.status == ModelStatus.READY:
                info.status = ModelStatus.NOT_DOWNLOADED
            result[name] = info.to_dict()
        return result

    def get_downloaded_models(self) -> list[str]:
        """Get list of downloaded model names."""
        return [
            name for name, info in self._models_info.items()
            if info.status == ModelStatus.READY
        ]

    def is_model_downloaded(self, model_name: str) -> bool:
        """Check if a model is downloaded and ready."""
        if model_name not in self._models_info:
            return False
        return self._get_model_path(model_name).exists()

    def get_model(self, model_name: str) -> Optional[WhisperModel]:
        """
        Get a loaded Whisper model, loading from cache or disk.
        Returns None if model is not downloaded.
        """
        if not self.is_model_downloaded(model_name):
            logger.warning(f"Model {model_name} is not downloaded")
            return None

        with self._model_lock:
            if model_name in self._model_cache:
                logger.debug(f"Returning cached model: {model_name}")
                return self._model_cache[model_name]

            # Load the model
            try:
                logger.info(f"Loading model: {model_name}")
                device = settings.get_device()
                compute_type = settings.compute_type

                # Adjust compute type for CPU
                if device == "cpu":
                    compute_type = "int8"

                model = WhisperModel(
                    model_name,
                    device=device,
                    compute_type=compute_type,
                    download_root=str(self._download_root),
                )
                self._model_cache[model_name] = model
                logger.info(f"Model {model_name} loaded successfully on {device}")
                return model

            except Exception as e:
                logger.error(f"Failed to load model {model_name}: {e}")
                self._models_info[model_name].status = ModelStatus.ERROR
                self._models_info[model_name].error_message = str(e)
                return None

    async def download_model(self, model_name: str) -> bool:
        """
        Download a Whisper model asynchronously.
        Returns True if successful, False otherwise.
        """
        if model_name not in WHISPER_MODELS:
            logger.error(f"Unknown model: {model_name}")
            return False

        if self.is_model_downloaded(model_name):
            logger.info(f"Model {model_name} is already downloaded")
            return True

        async with self._download_lock:
            # Double-check after acquiring lock
            if self.is_model_downloaded(model_name):
                return True

            self._models_info[model_name].status = ModelStatus.DOWNLOADING
            self._models_info[model_name].download_progress = 0.0

            try:
                logger.info(f"Downloading model: {model_name}")

                # Run the download in a thread pool to not block
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(
                    None,
                    self._download_model_sync,
                    model_name
                )

                self._models_info[model_name].status = ModelStatus.READY
                self._models_info[model_name].download_progress = 100.0
                logger.info(f"Model {model_name} downloaded successfully")
                return True

            except Exception as e:
                logger.error(f"Failed to download model {model_name}: {e}")
                self._models_info[model_name].status = ModelStatus.ERROR
                self._models_info[model_name].error_message = str(e)
                return False

    def _download_model_sync(self, model_name: str) -> None:
        """Synchronously download a model (called from thread pool)."""
        device = settings.get_device()
        compute_type = settings.compute_type if device != "cpu" else "int8"

        # Creating the model will trigger download if not present
        _ = WhisperModel(
            model_name,
            device=device,
            compute_type=compute_type,
            download_root=str(self._download_root),
        )

    def delete_model(self, model_name: str) -> bool:
        """
        Delete a downloaded model.
        Returns True if successful, False otherwise.
        """
        if model_name not in self._models_info:
            logger.error(f"Unknown model: {model_name}")
            return False

        # Unload from cache first
        with self._model_lock:
            if model_name in self._model_cache:
                del self._model_cache[model_name]
                logger.info(f"Unloaded model {model_name} from cache")

        # Delete from disk
        model_path = self._get_model_path(model_name)
        if model_path.exists():
            try:
                shutil.rmtree(model_path)
                self._models_info[model_name].status = ModelStatus.NOT_DOWNLOADED
                logger.info(f"Deleted model {model_name} from disk")
                return True
            except Exception as e:
                logger.error(f"Failed to delete model {model_name}: {e}")
                self._models_info[model_name].error_message = str(e)
                return False

        self._models_info[model_name].status = ModelStatus.NOT_DOWNLOADED
        return True

    def unload_model(self, model_name: str) -> bool:
        """Unload a model from memory cache."""
        with self._model_lock:
            if model_name in self._model_cache:
                del self._model_cache[model_name]
                logger.info(f"Unloaded model {model_name} from cache")
                return True
        return False

    def get_default_model(self) -> str:
        """Get the default model name."""
        return self._default_model

    def set_default_model(self, model_name: str) -> bool:
        """Set the default model. Model must be downloaded."""
        if model_name not in WHISPER_MODELS:
            logger.error(f"Unknown model: {model_name}")
            return False

        if not self.is_model_downloaded(model_name):
            logger.error(f"Model {model_name} is not downloaded")
            return False

        self._default_model = model_name
        logger.info(f"Default model set to: {model_name}")
        return True

    def get_cache_status(self) -> Dict[str, bool]:
        """Get which models are currently loaded in cache."""
        with self._model_lock:
            return {name: True for name in self._model_cache}

    def get_disk_usage(self) -> Dict[str, Any]:
        """Get disk usage information for models directory."""
        total_size = 0
        model_sizes = {}

        for model_name in WHISPER_MODELS:
            model_path = self._get_model_path(model_name)
            if model_path.exists():
                size = sum(f.stat().st_size for f in model_path.rglob("*") if f.is_file())
                model_sizes[model_name] = size
                total_size += size

        # Get free space
        try:
            stat = os.statvfs(self._download_root)
            free_space = stat.f_bavail * stat.f_frsize
        except (OSError, AttributeError):
            # Windows fallback
            try:
                import ctypes
                free_bytes = ctypes.c_ulonglong(0)
                ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(str(self._download_root)),
                    None, None, ctypes.pointer(free_bytes)
                )
                free_space = free_bytes.value
            except Exception:
                free_space = 0

        return {
            "total_size_bytes": total_size,
            "total_size_gb": round(total_size / (1024 ** 3), 2),
            "free_space_bytes": free_space,
            "free_space_gb": round(free_space / (1024 ** 3), 2),
            "model_sizes": model_sizes,
            "download_root": str(self._download_root),
        }


# Global model manager instance
model_manager = ModelManager()
