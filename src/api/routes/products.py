"""
Product management API routes.
"""
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.core.database import get_db
from src.models.user import User
from src.models.product import Product, ProductImage, ProductCategory
from src.api.schemas import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductImageCreate,
    ProductImageResponse,
    CategoryCreate,
    CategoryResponse,
    PaginatedResponse,
)
from src.api.deps import get_current_user, PaginationParams
from src.engines.product_intelligence import ProductIntelligenceEngine

router = APIRouter(prefix="/products", tags=["Products"])

# Initialize engine
product_intelligence = ProductIntelligenceEngine()


@router.get("", response_model=PaginatedResponse)
async def list_products(
    pagination: PaginationParams = Depends(),
    status_filter: Optional[str] = None,
    category_id: Optional[uuid.UUID] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List products for the organization."""
    query = select(Product).where(
        Product.organization_id == current_user.organization_id
    )

    # Apply filters
    if status_filter:
        query = query.where(Product.status == status_filter)
    if category_id:
        query = query.where(Product.category_id == category_id)
    if search:
        query = query.where(
            Product.name.ilike(f"%{search}%") |
            Product.sku.ilike(f"%{search}%")
        )

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply pagination
    query = query.offset(pagination.offset).limit(pagination.page_size)
    result = await db.execute(query)
    products = result.scalars().all()

    return PaginatedResponse(
        items=[ProductResponse.model_validate(p) for p in products],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        pages=(total + pagination.page_size - 1) // pagination.page_size,
    )


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new product."""
    # Check for duplicate SKU
    result = await db.execute(
        select(Product).where(
            Product.organization_id == current_user.organization_id,
            Product.sku == product_data.sku
        )
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product with this SKU already exists"
        )

    product = Product(
        organization_id=current_user.organization_id,
        **product_data.model_dump()
    )
    db.add(product)
    await db.commit()
    await db.refresh(product)

    return product


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific product."""
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    return product


@router.patch("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: uuid.UUID,
    product_data: ProductUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update a product."""
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Update fields
    for field, value in product_data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)

    await db.commit()
    await db.refresh(product)

    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a product."""
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    await db.delete(product)
    await db.commit()


@router.post("/{product_id}/analyze")
async def analyze_product(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Analyze a product for video generation."""
    result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    product = result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Run analysis
    analysis = await product_intelligence.analyze_product(product.to_dict())

    # Update product with analysis
    product.analyzed = True
    product.analysis_data = analysis
    product.recommended_video_settings = analysis.get("visualization_requirements", {})

    await db.commit()

    return analysis


# Product Images
@router.get("/{product_id}/images", response_model=list[ProductImageResponse])
async def list_product_images(
    product_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List images for a product."""
    # Verify product ownership
    product_result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    if not product_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    result = await db.execute(
        select(ProductImage)
        .where(ProductImage.product_id == product_id)
        .order_by(ProductImage.position)
    )
    return result.scalars().all()


@router.post("/{product_id}/images", response_model=ProductImageResponse)
async def add_product_image(
    product_id: uuid.UUID,
    image_data: ProductImageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Add an image to a product."""
    # Verify product ownership
    product_result = await db.execute(
        select(Product).where(
            Product.id == product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    if not product_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    image = ProductImage(
        product_id=product_id,
        url=image_data.url,
        filename=image_data.url.split("/")[-1],
        image_type=image_data.image_type,
        alt_text=image_data.alt_text,
        position=image_data.position,
        is_primary=image_data.image_type == "primary",
    )
    db.add(image)
    await db.commit()
    await db.refresh(image)

    return image


# Categories
@router.get("/categories/", response_model=list[CategoryResponse])
async def list_categories(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List product categories."""
    result = await db.execute(
        select(ProductCategory).where(
            ProductCategory.organization_id == current_user.organization_id
        )
    )
    return result.scalars().all()


@router.post("/categories/", response_model=CategoryResponse)
async def create_category(
    category_data: CategoryCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a product category."""
    category = ProductCategory(
        organization_id=current_user.organization_id,
        **category_data.model_dump()
    )
    db.add(category)
    await db.commit()
    await db.refresh(category)

    return category
