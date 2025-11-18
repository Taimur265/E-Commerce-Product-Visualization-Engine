"""
Application configuration settings using Pydantic Settings.
"""
from functools import lru_cache
from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # Application
    app_name: str = "E-Commerce Product Visualization Engine"
    app_version: str = "1.0.0"
    debug: bool = False
    environment: str = "development"
    secret_key: str = "your-secret-key-change-in-production"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/product_viz"
    database_pool_size: int = 20
    database_max_overflow: int = 10

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    celery_broker_url: str = "redis://localhost:6379/1"
    celery_result_backend: str = "redis://localhost:6379/2"

    # Storage
    storage_backend: str = "local"  # local, s3, gcs
    local_storage_path: str = "./storage"

    # AWS S3
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"
    s3_bucket_name: str = "product-visualization"

    # Google Cloud
    gcp_project_id: Optional[str] = None
    gcp_credentials_path: Optional[str] = None
    gcs_bucket_name: str = "product-visualization"

    # Video Generation (VEO/Vertex AI)
    vertex_ai_location: str = "us-central1"
    veo_model_id: str = "veo-001"
    video_generation_timeout: int = 600
    max_video_duration: int = 30
    default_video_resolution: str = "1080p"

    # Image Analysis
    vision_api_enabled: bool = True
    max_image_size_mb: int = 20
    supported_image_formats: list = ["jpg", "jpeg", "png", "webp"]

    # Authentication
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # Rate Limiting
    rate_limit_requests: int = 100
    rate_limit_window: int = 60

    # E-commerce Integrations
    shopify_api_key: Optional[str] = None
    shopify_api_secret: Optional[str] = None
    woocommerce_consumer_key: Optional[str] = None
    woocommerce_consumer_secret: Optional[str] = None

    # Stripe Billing
    stripe_api_key: Optional[str] = None
    stripe_webhook_secret: Optional[str] = None

    # Email
    smtp_host: str = "localhost"
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    from_email: str = "noreply@productviz.com"

    # Monitoring
    sentry_dsn: Optional[str] = None
    log_level: str = "INFO"

    # Video Generation Pricing (per video in cents)
    price_per_video_basic: int = 100  # $1.00
    price_per_video_standard: int = 250  # $2.50
    price_per_video_premium: int = 500  # $5.00

    # Generation Limits
    max_batch_size: int = 1000
    max_concurrent_generations: int = 50
    generation_queue_timeout: int = 3600


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
