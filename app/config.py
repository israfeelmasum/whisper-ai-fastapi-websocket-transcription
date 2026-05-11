"""
Configuration settings for the Live Transcription API.
"""
import os
from pathlib import Path
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Server settings
    host: str = Field(default="0.0.0.0", alias="HOST")
    port: int = Field(default=8010, alias="PORT")
    debug: bool = Field(default=False, alias="DEBUG")

    # Security keys
    session_secret_key: str = Field(
        default="change-me-session-secret-key",
        alias="SESSION_SECRET_KEY",
        description="Secret key required for transcription sessions"
    )
    model_manager_secret: str = Field(
        default="change-me-model-manager-secret",
        alias="MODEL_MANAGER_SECRET",
        description="Secret key required for model management operations"
    )

    # Whisper settings
    default_whisper_model: str = Field(default="small", alias="DEFAULT_WHISPER_MODEL")
    models_download_root: Path = Field(default=Path("/app/models"), alias="MODELS_DOWNLOAD_ROOT")
    device: str = Field(default="auto", alias="DEVICE")
    compute_type: str = Field(default="float16", alias="COMPUTE_TYPE")

    # Audio settings
    sample_rate: int = Field(default=16000, alias="SAMPLE_RATE")
    chunk_duration_ms: int = Field(default=500, alias="CHUNK_DURATION_MS")

    # Transcription settings
    default_language: Optional[str] = Field(default=None, alias="DEFAULT_LANGUAGE")
    beam_size: int = Field(default=5, alias="BEAM_SIZE")
    vad_filter: bool = Field(default=True, alias="VAD_FILTER")

    # Paths
    logs_dir: Path = Field(default=Path("/app/logs"), alias="LOGS_DIR")
    uploads_dir: Path = Field(default=Path("/app/uploads"), alias="UPLOADS_DIR")
    transcripts_dir: Path = Field(default=Path("/app/transcripts"), alias="TRANSCRIPTS_DIR")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    def get_device(self) -> str:
        """Determine the compute device to use."""
        if self.device == "auto":
            try:
                import torch
                return "cuda" if torch.cuda.is_available() else "cpu"
            except ImportError:
                return "cpu"
        return self.device

    def ensure_directories(self) -> None:
        """Create required directories if they don't exist."""
        self.models_download_root.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.transcripts_dir.mkdir(parents=True, exist_ok=True)


# Known Whisper models with their approximate sizes
WHISPER_MODELS = {
    "tiny": {"size_mb": 28, "description": "Fastest, lowest accuracy"},
    "base": {"size_mb": 142, "description": "Fast, basic accuracy"},
    "small": {"size_mb": 476, "description": "Balanced speed and accuracy"},
    "medium": {"size_mb": 1500, "description": "Good accuracy, slower"},
    "large-v3": {"size_mb": 3000, "description": "Best accuracy, slowest"},
}

# Global settings instance
settings = Settings()
settings.ensure_directories()
