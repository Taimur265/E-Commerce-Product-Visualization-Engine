"""
E-commerce platform integration models.
"""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, Integer, ForeignKey, Text, Enum as SQLEnum, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from src.models.base import Base, TimestampMixin


class PlatformType(str, enum.Enum):
    """Supported e-commerce platforms."""
    SHOPIFY = "shopify"
    WOOCOMMERCE = "woocommerce"
    MAGENTO = "magento"
    BIGCOMMERCE = "bigcommerce"
    AMAZON = "amazon"
    EBAY = "ebay"
    WALMART = "walmart"
    ETSY = "etsy"
    CUSTOM = "custom"


class IntegrationStatus(str, enum.Enum):
    """Integration connection status."""
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    PENDING = "pending"


class SyncStatus(str, enum.Enum):
    """Sync operation status."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"


class PlatformIntegration(Base, TimestampMixin):
    """E-commerce platform integration configuration."""

    __tablename__ = "platform_integrations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    # Platform info
    platform_type: Mapped[PlatformType] = mapped_column(
        SQLEnum(PlatformType), nullable=False
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    # Connection details
    store_url: Mapped[Optional[str]] = mapped_column(String(500))
    store_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Authentication
    access_token: Mapped[Optional[str]] = mapped_column(Text)  # Encrypted
    refresh_token: Mapped[Optional[str]] = mapped_column(Text)  # Encrypted
    token_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # API credentials (for non-OAuth)
    api_key: Mapped[Optional[str]] = mapped_column(Text)  # Encrypted
    api_secret: Mapped[Optional[str]] = mapped_column(Text)  # Encrypted

    # Status
    status: Mapped[IntegrationStatus] = mapped_column(
        SQLEnum(IntegrationStatus), default=IntegrationStatus.PENDING
    )
    last_connected_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    last_error: Mapped[Optional[str]] = mapped_column(Text)

    # Sync settings
    auto_sync_products: Mapped[bool] = mapped_column(Boolean, default=True)
    auto_publish_videos: Mapped[bool] = mapped_column(Boolean, default=False)
    sync_interval_minutes: Mapped[int] = mapped_column(Integer, default=60)

    # Sync tracking
    last_sync_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    products_synced: Mapped[int] = mapped_column(Integer, default=0)

    # Webhook
    webhook_url: Mapped[Optional[str]] = mapped_column(String(500))
    webhook_secret: Mapped[Optional[str]] = mapped_column(String(255))

    # Settings
    settings: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Active
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class IntegrationSync(Base, TimestampMixin):
    """Record of sync operations with platforms."""

    __tablename__ = "integration_syncs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    integration_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("platform_integrations.id"), nullable=False
    )

    # Sync type
    sync_type: Mapped[str] = mapped_column(String(50), nullable=False)  # full, incremental, products, videos

    # Status
    status: Mapped[SyncStatus] = mapped_column(
        SQLEnum(SyncStatus), default=SyncStatus.PENDING
    )

    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Results
    items_processed: Mapped[int] = mapped_column(Integer, default=0)
    items_created: Mapped[int] = mapped_column(Integer, default=0)
    items_updated: Mapped[int] = mapped_column(Integer, default=0)
    items_failed: Mapped[int] = mapped_column(Integer, default=0)

    # Errors
    errors: Mapped[list] = mapped_column(JSONB, default=list)

    # Triggered by
    triggered_by: Mapped[str] = mapped_column(String(50), default="manual")  # manual, scheduled, webhook


class MarketplaceListing(Base, TimestampMixin):
    """Track product listings on marketplaces."""

    __tablename__ = "marketplace_listings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    integration_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("platform_integrations.id"), nullable=False
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )
    video_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("generated_videos.id")
    )

    # External identifiers
    external_listing_id: Mapped[str] = mapped_column(String(255), nullable=False)
    external_product_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Listing URL
    listing_url: Mapped[Optional[str]] = mapped_column(String(1000))

    # Video publishing status
    video_published: Mapped[bool] = mapped_column(Boolean, default=False)
    video_published_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    external_video_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_synced_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Performance tracking
    views: Mapped[int] = mapped_column(Integer, default=0)
    clicks: Mapped[int] = mapped_column(Integer, default=0)
    conversions: Mapped[int] = mapped_column(Integer, default=0)
