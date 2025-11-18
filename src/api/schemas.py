"""
Pydantic schemas for API request/response validation.
"""
import uuid
from datetime import datetime
from typing import Optional, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Base schemas
class BaseSchema(BaseModel):
    """Base schema with common configuration."""
    model_config = ConfigDict(from_attributes=True)


# User schemas
class UserCreate(BaseModel):
    """Schema for creating a user."""
    email: EmailStr
    password: str = Field(..., min_length=8)
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    organization_name: str


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserResponse(BaseSchema):
    """Schema for user response."""
    id: uuid.UUID
    email: str
    first_name: Optional[str]
    last_name: Optional[str]
    organization_id: uuid.UUID
    role: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    """Schema for token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


# Organization schemas
class OrganizationResponse(BaseSchema):
    """Schema for organization response."""
    id: uuid.UUID
    name: str
    slug: str
    subscription_tier: str
    monthly_video_limit: int
    monthly_videos_used: int
    is_active: bool


# Product schemas
class ProductCreate(BaseModel):
    """Schema for creating a product."""
    sku: str
    name: str
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[uuid.UUID] = None
    brand: Optional[str] = None
    materials: list[str] = []
    colors: list[str] = []
    dimensions: dict = {}
    tags: list[str] = []
    external_id: Optional[str] = None


class ProductUpdate(BaseModel):
    """Schema for updating a product."""
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    category_id: Optional[uuid.UUID] = None
    brand: Optional[str] = None
    materials: Optional[list[str]] = None
    colors: Optional[list[str]] = None
    dimensions: Optional[dict] = None
    tags: Optional[list[str]] = None
    status: Optional[str] = None


class ProductResponse(BaseSchema):
    """Schema for product response."""
    id: uuid.UUID
    organization_id: uuid.UUID
    sku: str
    name: str
    description: Optional[str]
    price: Optional[float]
    brand: Optional[str]
    materials: list
    colors: list
    status: str
    analyzed: bool
    created_at: datetime


class ProductImageCreate(BaseModel):
    """Schema for adding product image."""
    url: str
    image_type: str = "primary"
    alt_text: Optional[str] = None
    position: int = 0


class ProductImageResponse(BaseSchema):
    """Schema for product image response."""
    id: uuid.UUID
    product_id: uuid.UUID
    url: str
    image_type: str
    is_primary: bool
    width: Optional[int]
    height: Optional[int]


# Category schemas
class CategoryCreate(BaseModel):
    """Schema for creating a category."""
    name: str
    slug: str
    description: Optional[str] = None
    parent_id: Optional[uuid.UUID] = None


class CategoryResponse(BaseSchema):
    """Schema for category response."""
    id: uuid.UUID
    name: str
    slug: str
    description: Optional[str]
    parent_id: Optional[uuid.UUID]


# Video generation schemas
class VideoGenerationCreate(BaseModel):
    """Schema for requesting video generation."""
    product_id: uuid.UUID
    quality: str = "standard"  # basic, standard, premium
    duration: int = Field(default=15, ge=5, le=30)
    resolution: str = "1080p"
    aspect_ratio: str = "16:9"

    context_type: Optional[str] = None
    style_preferences: dict = {}
    target_markets: list[str] = []

    generate_variations: bool = False
    num_variations: int = Field(default=3, ge=1, le=5)

    custom_prompt: Optional[str] = None
    template_id: Optional[uuid.UUID] = None


class VideoGenerationResponse(BaseSchema):
    """Schema for video generation response."""
    id: uuid.UUID
    product_id: uuid.UUID
    status: str
    quality: str

    video_url: Optional[str]
    thumbnail_url: Optional[str]

    duration: Optional[float]
    resolution: str
    file_size: Optional[int]

    generation_cost: int
    created_at: datetime
    completed_at: Optional[datetime]


class VideoPreviewResponse(BaseModel):
    """Schema for video generation preview."""
    prompt_preview: str
    estimated_cost_cents: int
    estimated_duration: int
    resolution: str
    context_recommendation: Optional[dict]


# Batch generation schemas
class BatchGenerationCreate(BaseModel):
    """Schema for batch video generation."""
    name: str
    description: Optional[str] = None
    product_ids: list[uuid.UUID]
    settings: dict = {}
    template_id: Optional[uuid.UUID] = None
    priority: int = Field(default=5, ge=1, le=10)


class BatchGenerationResponse(BaseSchema):
    """Schema for batch generation response."""
    id: uuid.UUID
    name: str
    status: str
    total_videos: int
    completed_videos: int
    failed_videos: int
    estimated_cost: int
    actual_cost: int
    created_at: datetime


# A/B Test schemas
class ABTestCreate(BaseModel):
    """Schema for creating an A/B test."""
    product_id: uuid.UUID
    name: str
    description: Optional[str] = None
    hypothesis: Optional[str] = None
    test_type: str
    traffic_split: dict = {}
    min_sample_size: int = 1000
    primary_metric: str = "conversion_rate"


class ABTestResponse(BaseSchema):
    """Schema for A/B test response."""
    id: uuid.UUID
    product_id: uuid.UUID
    name: str
    status: str
    test_type: str
    start_date: Optional[datetime]
    end_date: Optional[datetime]
    winner_variant_id: Optional[uuid.UUID]
    results_summary: dict


# Integration schemas
class IntegrationCreate(BaseModel):
    """Schema for creating platform integration."""
    platform_type: str
    name: str
    store_url: Optional[str] = None
    api_key: Optional[str] = None
    api_secret: Optional[str] = None


class IntegrationResponse(BaseSchema):
    """Schema for integration response."""
    id: uuid.UUID
    platform_type: str
    name: str
    store_url: Optional[str]
    status: str
    auto_sync_products: bool
    last_sync_at: Optional[datetime]
    products_synced: int


# Analytics schemas
class AnalyticsQuery(BaseModel):
    """Schema for analytics query."""
    video_ids: Optional[list[uuid.UUID]] = None
    product_ids: Optional[list[uuid.UUID]] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    metrics: list[str] = ["views", "conversions"]
    group_by: str = "day"


class AnalyticsSummary(BaseModel):
    """Schema for analytics summary."""
    total_views: int
    total_conversions: int
    conversion_rate: float
    total_revenue: int
    avg_view_duration: float
    data_points: list[dict]


# Catalog import schemas
class CatalogImport(BaseModel):
    """Schema for catalog import."""
    format: str = "csv"  # csv, json
    url: Optional[str] = None
    mapping: dict = {}


class CatalogImportResponse(BaseModel):
    """Schema for catalog import response."""
    import_id: uuid.UUID
    status: str
    total_products: int
    imported: int
    failed: int
    errors: list[dict]


# Webhook schemas
class WebhookEvent(BaseModel):
    """Schema for webhook event."""
    event_type: str
    resource_type: str
    resource_id: uuid.UUID
    data: dict
    timestamp: datetime


# Error schemas
class ErrorResponse(BaseModel):
    """Schema for error response."""
    error: str
    message: str
    details: Optional[dict] = None


# Pagination
class PaginatedResponse(BaseModel):
    """Schema for paginated response."""
    items: list[Any]
    total: int
    page: int
    page_size: int
    pages: int
