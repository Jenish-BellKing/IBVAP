"""
Application configuration module.
Loads settings from environment variables.
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str = Field(
        default="sqlite:///./ibvap.db",
        description="Database connection URL"
    )

    # Video Sources
    VIDEO_SOURCE: str = Field(
        default="./test-data/videos/sample.mp4",
        description="RTSP stream URL or local video file path"
    )

    # Detection Configuration
    MODEL_NAME: str = Field(
        default="yolov8n.pt",
        description="YOLO model variant to use"
    )
    CONFIDENCE_THRESHOLD: float = Field(
        default=0.5,
        ge=0.0,
        le=1.0,
        description="Minimum confidence for detections"
    )
    INFERENCE_DEVICE: str = Field(
        default="cpu",
        description="Device for inference (cpu or cuda)"
    )

    # Tracking Configuration
    TRACKING_ENABLED: bool = Field(
        default=True,
        description="Enable object tracking"
    )
    TRACKING_MAX_AGE: int = Field(
        default=30,
        description="Maximum frames to keep track alive"
    )
    TRACKING_MIN_HITS: int = Field(
        default=3,
        description="Minimum hits before track is confirmed"
    )

    # Zone Configuration
    ZONES_CONFIG: str = Field(
        default="./configs/zones.yaml",
        description="Path to zones configuration file"
    )

    # Alert Configuration
    ALERT_COOLDOWN_SECONDS: int = Field(
        default=5,
        description="Cooldown period between alerts for same object"
    )

    # Server Configuration
    API_HOST: str = Field(default="0.0.0.0")
    API_PORT: int = Field(default=8000)
    DEBUG: bool = Field(default=True)

    # Security
    SECRET_KEY: str = Field(
        default="dev-secret-key-change-in-production",
        description="Secret key for signing tokens"
    )
    ALLOWED_ORIGINS: str = Field(
        default="http://localhost:3000,http://localhost:5173",
        description="Comma-separated allowed CORS origins"
    )

    # Logging
    LOG_LEVEL: str = Field(default="INFO")

    @property
    def allowed_origins_list(self) -> list[str]:
        """Parse allowed origins into a list."""
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()
