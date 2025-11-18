"""
Video generation and output models.
"""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, Integer, Float, ForeignKey, Text, Enum as SQLEnum, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from src.models.base import Base, TimestampMixin


class VideoStatus(str, enum.Enum):
    """Status of generated video."""
    PENDING = "pending"
    QUEUED = "queued"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class VideoQuality(str, enum.Enum):
    """Video quality/tier."""
    BASIC = "basic"
    STANDARD = "standard"
    PREMIUM = "premium"


class VideoTemplate(Base, TimestampMixin):
    """Reusable video generation template."""

    __tablename__ = "video_templates"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id")
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Template type
    template_type: Mapped[str] = mapped_column(String(50), nullable=False)  # category, style, context

    # Video settings
    duration: Mapped[int] = mapped_column(Integer, default=15)  # seconds
    resolution: Mapped[str] = mapped_column(String(20), default="1080p")
    aspect_ratio: Mapped[str] = mapped_column(String(10), default="16:9")
    fps: Mapped[int] = mapped_column(Integer, default=30)

    # Generation parameters
    context_settings: Mapped[dict] = mapped_column(JSONB, default=dict)
    camera_settings: Mapped[dict] = mapped_column(JSONB, default=dict)
    physics_settings: Mapped[dict] = mapped_column(JSONB, default=dict)
    style_settings: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Prompt templates
    prompt_template: Mapped[Optional[str]] = mapped_column(Text)

    # Is public template
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class GenerationJob(Base, TimestampMixin):
    """Batch video generation job."""

    __tablename__ = "generation_jobs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Job status
    status: Mapped[VideoStatus] = mapped_column(
        SQLEnum(VideoStatus), default=VideoStatus.PENDING
    )

    # Job configuration
    settings: Mapped[dict] = mapped_column(JSONB, default=dict)
    template_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("video_templates.id")
    )

    # Progress tracking
    total_videos: Mapped[int] = mapped_column(Integer, default=0)
    completed_videos: Mapped[int] = mapped_column(Integer, default=0)
    failed_videos: Mapped[int] = mapped_column(Integer, default=0)

    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Cost tracking
    estimated_cost: Mapped[int] = mapped_column(Integer, default=0)  # cents
    actual_cost: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Priority
    priority: Mapped[int] = mapped_column(Integer, default=5)  # 1-10, higher is more priority


class GeneratedVideo(Base, TimestampMixin):
    """Generated product video."""

    __tablename__ = "generated_videos"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    job_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generation_jobs.id")
    )

    # Video info
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Status
    status: Mapped[VideoStatus] = mapped_column(
        SQLEnum(VideoStatus), default=VideoStatus.PENDING
    )
    quality: Mapped[VideoQuality] = mapped_column(
        SQLEnum(VideoQuality), default=VideoQuality.STANDARD
    )

    # Video file
    video_url: Mapped[Optional[str]] = mapped_column(String(1000))
    storage_path: Mapped[Optional[str]] = mapped_column(String(500))
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(1000))

    # Video properties
    duration: Mapped[Optional[float]] = mapped_column(Float)  # seconds
    resolution: Mapped[str] = mapped_column(String(20), default="1080p")
    aspect_ratio: Mapped[str] = mapped_column(String(10), default="16:9")
    fps: Mapped[int] = mapped_column(Integer, default=30)
    file_size: Mapped[Optional[int]] = mapped_column(Integer)  # bytes

    # Generation parameters used
    generation_params: Mapped[dict] = mapped_column(JSONB, default=dict)

    # VEO/AI specific
    prompt_used: Mapped[Optional[str]] = mapped_column(Text)
    model_version: Mapped[Optional[str]] = mapped_column(String(50))
    generation_id: Mapped[Optional[str]] = mapped_column(String(255))  # External API ID

    # Context and settings
    context_type: Mapped[Optional[str]] = mapped_column(String(100))  # studio, lifestyle, action
    camera_movement: Mapped[Optional[str]] = mapped_column(String(100))  # orbit, zoom, pan
    background_type: Mapped[Optional[str]] = mapped_column(String(100))

    # Processing times
    queued_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    processing_time_seconds: Mapped[Optional[int]] = mapped_column(Integer)

    # Cost
    generation_cost: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Approval workflow
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)
    approved_by_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    rejection_reason: Mapped[Optional[str]] = mapped_column(Text)

    # Publishing
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    published_platforms: Mapped[list] = mapped_column(JSONB, default=list)

    # Error handling
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    retry_count: Mapped[int] = mapped_column(Integer, default=0)

    # Relationships
    variations: Mapped[list["VideoVariation"]] = relationship(
        "VideoVariation", back_populates="parent_video", cascade="all, delete-orphan"
    )


class VideoVariation(Base, TimestampMixin):
    """Variation of a generated video for A/B testing."""

    __tablename__ = "video_variations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    parent_video_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generated_videos.id"), nullable=False
    )

    # Variation info
    variation_name: Mapped[str] = mapped_column(String(100), nullable=False)
    variation_type: Mapped[str] = mapped_column(String(50), nullable=False)  # context, angle, duration, style

    # Video file
    video_url: Mapped[Optional[str]] = mapped_column(String(1000))
    storage_path: Mapped[Optional[str]] = mapped_column(String(500))
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(1000))

    # Video properties
    duration: Mapped[Optional[float]] = mapped_column(Float)
    file_size: Mapped[Optional[int]] = mapped_column(Integer)

    # What's different
    variation_params: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Status
    status: Mapped[VideoStatus] = mapped_column(
        SQLEnum(VideoStatus), default=VideoStatus.PENDING
    )

    # Performance metrics
    views: Mapped[int] = mapped_column(Integer, default=0)
    conversions: Mapped[int] = mapped_column(Integer, default=0)
    conversion_rate: Mapped[Optional[float]] = mapped_column(Float)

    # Relationships
    parent_video: Mapped["GeneratedVideo"] = relationship(
        "GeneratedVideo", back_populates="variations"
    )


class VideoGeneration(Base, TimestampMixin):
    """Track individual video generation attempts/retries."""

    __tablename__ = "video_generations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    video_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generated_videos.id"), nullable=False
    )

    # Attempt info
    attempt_number: Mapped[int] = mapped_column(Integer, default=1)

    # External API tracking
    external_request_id: Mapped[Optional[str]] = mapped_column(String(255))
    external_status: Mapped[Optional[str]] = mapped_column(String(50))

    # Request/Response
    request_payload: Mapped[dict] = mapped_column(JSONB, default=dict)
    response_payload: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Timing
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Result
    success: Mapped[bool] = mapped_column(Boolean, default=False)
    error_code: Mapped[Optional[str]] = mapped_column(String(50))
    error_message: Mapped[Optional[str]] = mapped_column(Text)
