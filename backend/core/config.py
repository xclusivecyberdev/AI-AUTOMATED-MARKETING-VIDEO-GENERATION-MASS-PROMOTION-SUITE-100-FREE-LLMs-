"""
Configuration settings for AI Marketing Suite
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """Application settings"""

    # Application
    APP_NAME: str = "AI Marketing Suite"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql://marketing_user:marketing_pass_change_in_production@localhost:5432/marketing_suite"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # MinIO / S3
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_BUCKET_NAME: str = "marketing-assets"
    MINIO_SECURE: bool = False

    # LLM Models
    LLM_MODEL_PATH: str = "./storage/models"
    LLM_DEFAULT_MODEL: str = "mixtral-8x7b"
    LLM_CONTEXT_LENGTH: int = 4096
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 2048

    # Available LLM Models
    AVAILABLE_MODELS: List[str] = [
        "llama-2-7b",
        "llama-2-13b",
        "mixtral-8x7b",
        "mistral-7b",
        "falcon-7b",
        "gemma-7b"
    ]

    # Video Generation
    VIDEO_OUTPUT_PATH: str = "./storage/videos"
    IMAGE_OUTPUT_PATH: str = "./storage/images"
    STABLE_DIFFUSION_MODEL: str = "stabilityai/stable-diffusion-2-1"
    VIDEO_DEFAULT_FPS: int = 30
    VIDEO_DEFAULT_RESOLUTION: str = "1920x1080"

    # Text-to-Speech
    TTS_ENGINE: str = "coqui"  # Options: coqui, gtts, pyttsx3
    TTS_LANGUAGE: str = "en"
    TTS_VOICE: str = "p336"  # Coqui voice

    # Email Settings
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    SMTP_FROM_NAME: str = "AI Marketing Suite"

    # Email Sending Limits
    EMAIL_DAILY_LIMIT: int = 500
    EMAIL_HOURLY_LIMIT: int = 50
    EMAIL_BATCH_SIZE: int = 10
    EMAIL_DELAY_SECONDS: int = 2

    # Social Media
    TWITTER_API_KEY: Optional[str] = None
    TWITTER_API_SECRET: Optional[str] = None
    FACEBOOK_APP_ID: Optional[str] = None
    FACEBOOK_APP_SECRET: Optional[str] = None
    INSTAGRAM_USERNAME: Optional[str] = None
    INSTAGRAM_PASSWORD: Optional[str] = None
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None

    # SEO Settings
    SEO_MIN_WORD_COUNT: int = 1000
    SEO_MAX_WORD_COUNT: int = 3000
    SEO_KEYWORD_DENSITY: float = 2.5  # Percentage
    SEO_TARGET_READABILITY: int = 60  # Flesch reading ease

    # Backlink Settings
    BACKLINK_DAILY_LIMIT: int = 50
    BACKLINK_DELAY_MIN: int = 60  # seconds
    BACKLINK_DELAY_MAX: int = 180  # seconds

    # SERP Settings
    SERP_CHECK_FREQUENCY: int = 24  # hours
    SERP_MAX_KEYWORDS: int = 100

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8000",
    ]

    # Celery
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    # File Upload
    MAX_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB

    # Cache
    CACHE_TTL: int = 3600  # 1 hour

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
