"""
Analytics, A/B testing, and conversion tracking models.
"""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, Integer, Float, ForeignKey, Text, Enum as SQLEnum, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from src.models.base import Base, TimestampMixin


class ABTestStatus(str, enum.Enum):
    """Status of A/B test."""
    DRAFT = "draft"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class VideoAnalytics(Base, TimestampMixin):
    """Analytics for generated videos."""

    __tablename__ = "video_analytics"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    video_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generated_videos.id"), nullable=False
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    # Time period
    date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_type: Mapped[str] = mapped_column(String(20), default="daily")  # hourly, daily, weekly

    # View metrics
    views: Mapped[int] = mapped_column(Integer, default=0)
    unique_views: Mapped[int] = mapped_column(Integer, default=0)
    view_duration_avg: Mapped[Optional[float]] = mapped_column(Float)  # seconds
    view_completion_rate: Mapped[Optional[float]] = mapped_column(Float)  # percentage

    # Engagement
    plays: Mapped[int] = mapped_column(Integer, default=0)
    pauses: Mapped[int] = mapped_column(Integer, default=0)
    replays: Mapped[int] = mapped_column(Integer, default=0)
    shares: Mapped[int] = mapped_column(Integer, default=0)

    # Conversion metrics
    add_to_cart: Mapped[int] = mapped_column(Integer, default=0)
    purchases: Mapped[int] = mapped_column(Integer, default=0)
    revenue: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Conversion rates
    view_to_cart_rate: Mapped[Optional[float]] = mapped_column(Float)
    view_to_purchase_rate: Mapped[Optional[float]] = mapped_column(Float)

    # Source breakdown
    source_breakdown: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Device breakdown
    device_breakdown: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Geographic breakdown
    geo_breakdown: Mapped[dict] = mapped_column(JSONB, default=dict)


class ABTest(Base, TimestampMixin):
    """A/B test configuration."""

    __tablename__ = "ab_tests"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=False
    )

    # Test info
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    hypothesis: Mapped[Optional[str]] = mapped_column(Text)

    # Test type
    test_type: Mapped[str] = mapped_column(String(50), nullable=False)  # video_style, context, duration

    # Status
    status: Mapped[ABTestStatus] = mapped_column(
        SQLEnum(ABTestStatus), default=ABTestStatus.DRAFT
    )

    # Timing
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Configuration
    traffic_split: Mapped[dict] = mapped_column(JSONB, default=dict)  # variant_id: percentage
    min_sample_size: Mapped[int] = mapped_column(Integer, default=1000)
    confidence_level: Mapped[float] = mapped_column(Float, default=0.95)

    # Primary metric
    primary_metric: Mapped[str] = mapped_column(String(50), default="conversion_rate")

    # Results
    winner_variant_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    statistical_significance: Mapped[Optional[float]] = mapped_column(Float)
    results_summary: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Relationships
    variants: Mapped[list["ABTestVariant"]] = relationship(
        "ABTestVariant", back_populates="test", cascade="all, delete-orphan"
    )


class ABTestVariant(Base, TimestampMixin):
    """Variant in an A/B test."""

    __tablename__ = "ab_test_variants"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    test_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ab_tests.id"), nullable=False
    )
    video_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generated_videos.id"), nullable=False
    )

    # Variant info
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    is_control: Mapped[bool] = mapped_column(Boolean, default=False)

    # Traffic allocation
    traffic_percentage: Mapped[float] = mapped_column(Float, default=50.0)

    # Metrics
    impressions: Mapped[int] = mapped_column(Integer, default=0)
    conversions: Mapped[int] = mapped_column(Integer, default=0)
    revenue: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Calculated metrics
    conversion_rate: Mapped[Optional[float]] = mapped_column(Float)
    avg_order_value: Mapped[Optional[float]] = mapped_column(Float)
    confidence_interval: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Relationships
    test: Mapped["ABTest"] = relationship("ABTest", back_populates="variants")


class ConversionEvent(Base, TimestampMixin):
    """Individual conversion event for tracking."""

    __tablename__ = "conversion_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    video_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generated_videos.id"), nullable=False
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )

    # Event type
    event_type: Mapped[str] = mapped_column(String(50), nullable=False)  # view, play, add_to_cart, purchase

    # Event data
    event_data: Mapped[dict] = mapped_column(JSONB, default=dict)

    # User/session info
    session_id: Mapped[Optional[str]] = mapped_column(String(255))
    user_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Source
    source: Mapped[Optional[str]] = mapped_column(String(100))  # website, email, social
    platform: Mapped[Optional[str]] = mapped_column(String(100))  # shopify, amazon, etc

    # Device info
    device_type: Mapped[Optional[str]] = mapped_column(String(50))
    browser: Mapped[Optional[str]] = mapped_column(String(100))
    os: Mapped[Optional[str]] = mapped_column(String(100))

    # Location
    country: Mapped[Optional[str]] = mapped_column(String(2))
    region: Mapped[Optional[str]] = mapped_column(String(100))
    city: Mapped[Optional[str]] = mapped_column(String(100))

    # Value (for purchase events)
    value: Mapped[Optional[int]] = mapped_column(Integer)  # cents
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # A/B test tracking
    ab_test_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ab_tests.id")
    )
    ab_variant_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("ab_test_variants.id")
    )

    # Timestamp
    event_timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
