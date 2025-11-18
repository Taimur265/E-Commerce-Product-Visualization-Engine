"""
Billing, subscription, and usage tracking models.
"""
import uuid
from datetime import datetime
from typing import Optional
from sqlalchemy import String, Boolean, Integer, Float, ForeignKey, Text, Enum as SQLEnum, DateTime
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column
import enum

from src.models.base import Base, TimestampMixin


class SubscriptionStatus(str, enum.Enum):
    """Subscription status."""
    ACTIVE = "active"
    CANCELLED = "cancelled"
    PAST_DUE = "past_due"
    TRIALING = "trialing"
    PAUSED = "paused"


class InvoiceStatus(str, enum.Enum):
    """Invoice status."""
    DRAFT = "draft"
    OPEN = "open"
    PAID = "paid"
    VOID = "void"
    UNCOLLECTIBLE = "uncollectible"


class Subscription(Base, TimestampMixin):
    """Organization subscription."""

    __tablename__ = "subscriptions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    # Stripe integration
    stripe_subscription_id: Mapped[Optional[str]] = mapped_column(String(255))
    stripe_price_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Plan details
    plan_name: Mapped[str] = mapped_column(String(100), nullable=False)
    plan_tier: Mapped[str] = mapped_column(String(50), nullable=False)

    # Pricing
    base_price: Mapped[int] = mapped_column(Integer, default=0)  # cents/month
    per_video_price: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Limits
    monthly_video_credits: Mapped[int] = mapped_column(Integer, default=0)
    storage_limit_gb: Mapped[int] = mapped_column(Integer, default=0)
    api_rate_limit: Mapped[int] = mapped_column(Integer, default=1000)

    # Features
    features: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Status
    status: Mapped[SubscriptionStatus] = mapped_column(
        SQLEnum(SubscriptionStatus), default=SubscriptionStatus.TRIALING
    )

    # Billing period
    current_period_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    current_period_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Trial
    trial_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    trial_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Cancellation
    cancel_at_period_end: Mapped[bool] = mapped_column(Boolean, default=False)
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class CreditBalance(Base, TimestampMixin):
    """Track video generation credits."""

    __tablename__ = "credit_balances"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    # Balance
    total_credits: Mapped[int] = mapped_column(Integer, default=0)
    used_credits: Mapped[int] = mapped_column(Integer, default=0)
    reserved_credits: Mapped[int] = mapped_column(Integer, default=0)

    # Period
    period_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    @property
    def available_credits(self) -> int:
        """Get available credits."""
        return self.total_credits - self.used_credits - self.reserved_credits


class UsageRecord(Base, TimestampMixin):
    """Track usage for billing."""

    __tablename__ = "usage_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    # Usage type
    usage_type: Mapped[str] = mapped_column(String(50), nullable=False)  # video_generation, storage, api_call

    # Quantity
    quantity: Mapped[int] = mapped_column(Integer, default=1)
    unit: Mapped[str] = mapped_column(String(20), default="unit")

    # Cost
    unit_cost: Mapped[int] = mapped_column(Integer, default=0)  # cents
    total_cost: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Reference
    resource_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))
    resource_type: Mapped[Optional[str]] = mapped_column(String(50))

    # Metadata
    metadata: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Billing
    invoiced: Mapped[bool] = mapped_column(Boolean, default=False)
    invoice_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("invoices.id")
    )

    # Stripe
    stripe_usage_record_id: Mapped[Optional[str]] = mapped_column(String(255))


class Invoice(Base, TimestampMixin):
    """Invoice for organization."""

    __tablename__ = "invoices"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    # Stripe
    stripe_invoice_id: Mapped[Optional[str]] = mapped_column(String(255))

    # Invoice details
    invoice_number: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[InvoiceStatus] = mapped_column(
        SQLEnum(InvoiceStatus), default=InvoiceStatus.DRAFT
    )

    # Amounts
    subtotal: Mapped[int] = mapped_column(Integer, default=0)  # cents
    tax: Mapped[int] = mapped_column(Integer, default=0)  # cents
    total: Mapped[int] = mapped_column(Integer, default=0)  # cents
    amount_paid: Mapped[int] = mapped_column(Integer, default=0)  # cents
    amount_due: Mapped[int] = mapped_column(Integer, default=0)  # cents

    # Currency
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Line items
    line_items: Mapped[list] = mapped_column(JSONB, default=list)

    # Dates
    invoice_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    due_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    paid_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # Period
    period_start: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    period_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    # PDF
    pdf_url: Mapped[Optional[str]] = mapped_column(String(500))

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text)
