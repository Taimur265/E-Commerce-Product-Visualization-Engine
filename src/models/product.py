"""
Product and catalog models.
"""
import uuid
from typing import Optional
from sqlalchemy import String, Boolean, Integer, Float, ForeignKey, Text, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship
import enum

from src.models.base import Base, TimestampMixin


class ProductStatus(str, enum.Enum):
    """Product status in the system."""
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class ProductCategory(Base, TimestampMixin):
    """Product category for organization."""

    __tablename__ = "product_categories"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)

    # Parent category for hierarchy
    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("product_categories.id")
    )

    # Video generation defaults for category
    default_video_settings: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Recommended contexts for this category
    recommended_contexts: Mapped[list] = mapped_column(JSONB, default=list)

    # Physics settings for category
    physics_presets: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Relationships
    products: Mapped[list["Product"]] = relationship("Product", back_populates="category")


class Product(Base, TimestampMixin):
    """Product in the catalog."""

    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    organization_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False
    )
    category_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("product_categories.id")
    )

    # Basic info
    sku: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text)
    short_description: Mapped[Optional[str]] = mapped_column(String(500))

    # Pricing
    price: Mapped[Optional[float]] = mapped_column(Float)
    compare_at_price: Mapped[Optional[float]] = mapped_column(Float)
    currency: Mapped[str] = mapped_column(String(3), default="USD")

    # Physical attributes
    weight: Mapped[Optional[float]] = mapped_column(Float)
    weight_unit: Mapped[str] = mapped_column(String(10), default="kg")
    dimensions: Mapped[dict] = mapped_column(JSONB, default=dict)  # length, width, height

    # Product details
    brand: Mapped[Optional[str]] = mapped_column(String(255))
    manufacturer: Mapped[Optional[str]] = mapped_column(String(255))
    materials: Mapped[list] = mapped_column(JSONB, default=list)
    colors: Mapped[list] = mapped_column(JSONB, default=list)

    # Inventory
    inventory_quantity: Mapped[int] = mapped_column(Integer, default=0)

    # SEO
    meta_title: Mapped[Optional[str]] = mapped_column(String(255))
    meta_description: Mapped[Optional[str]] = mapped_column(String(500))
    tags: Mapped[list] = mapped_column(JSONB, default=list)

    # Status
    status: Mapped[ProductStatus] = mapped_column(
        SQLEnum(ProductStatus), default=ProductStatus.DRAFT
    )

    # Video generation analysis
    analyzed: Mapped[bool] = mapped_column(Boolean, default=False)
    analysis_data: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Recommended video settings based on analysis
    recommended_video_settings: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Custom video settings override
    custom_video_settings: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Target markets
    target_markets: Mapped[list] = mapped_column(JSONB, default=list)

    # External references
    external_id: Mapped[Optional[str]] = mapped_column(String(255))
    external_url: Mapped[Optional[str]] = mapped_column(String(1000))

    # Relationships
    category: Mapped[Optional["ProductCategory"]] = relationship(
        "ProductCategory", back_populates="products"
    )
    images: Mapped[list["ProductImage"]] = relationship(
        "ProductImage", back_populates="product", cascade="all, delete-orphan"
    )
    attributes: Mapped[list["ProductAttribute"]] = relationship(
        "ProductAttribute", back_populates="product", cascade="all, delete-orphan"
    )


class ProductImage(Base, TimestampMixin):
    """Product image for video generation."""

    __tablename__ = "product_images"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )

    # Image info
    url: Mapped[str] = mapped_column(String(1000), nullable=False)
    storage_path: Mapped[Optional[str]] = mapped_column(String(500))

    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(100), default="image/jpeg")
    file_size: Mapped[int] = mapped_column(Integer, default=0)

    # Image dimensions
    width: Mapped[Optional[int]] = mapped_column(Integer)
    height: Mapped[Optional[int]] = mapped_column(Integer)

    # Image type
    image_type: Mapped[str] = mapped_column(String(50), default="primary")  # primary, angle, detail, lifestyle
    alt_text: Mapped[Optional[str]] = mapped_column(String(500))

    # Sort order
    position: Mapped[int] = mapped_column(Integer, default=0)

    # Analysis results
    analysis_data: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Extracted features
    dominant_colors: Mapped[list] = mapped_column(JSONB, default=list)
    detected_objects: Mapped[list] = mapped_column(JSONB, default=list)
    texture_analysis: Mapped[dict] = mapped_column(JSONB, default=dict)

    # Is primary image for video generation
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    product: Mapped["Product"] = relationship("Product", back_populates="images")


class ProductAttribute(Base, TimestampMixin):
    """Custom product attributes."""

    __tablename__ = "product_attributes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id"), nullable=False
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    attribute_type: Mapped[str] = mapped_column(String(50), default="text")  # text, number, boolean, list

    # For display
    display_name: Mapped[Optional[str]] = mapped_column(String(255))
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True)

    # Relationships
    product: Mapped["Product"] = relationship("Product", back_populates="attributes")
