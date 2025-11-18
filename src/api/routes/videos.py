"""
Video generation API routes.
"""
import uuid
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from src.core.database import get_db
from src.models.user import User, Organization
from src.models.product import Product, ProductImage
from src.models.video import GeneratedVideo, GenerationJob, VideoTemplate
from src.api.schemas import (
    VideoGenerationCreate,
    VideoGenerationResponse,
    VideoPreviewResponse,
    BatchGenerationCreate,
    BatchGenerationResponse,
    PaginatedResponse,
)
from src.api.deps import get_current_user, get_current_organization, PaginationParams
from src.engines.video_generator import VideoGenerationEngine, VideoGenerationRequest

router = APIRouter(prefix="/videos", tags=["Videos"])

# Initialize engine
video_generator = VideoGenerationEngine()


@router.get("", response_model=PaginatedResponse)
async def list_videos(
    pagination: PaginationParams = Depends(),
    status_filter: Optional[str] = None,
    product_id: Optional[uuid.UUID] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List generated videos for the organization."""
    query = select(GeneratedVideo).where(
        GeneratedVideo.organization_id == current_user.organization_id
    )

    if status_filter:
        query = query.where(GeneratedVideo.status == status_filter)
    if product_id:
        query = query.where(GeneratedVideo.product_id == product_id)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply pagination and ordering
    query = query.order_by(GeneratedVideo.created_at.desc())
    query = query.offset(pagination.offset).limit(pagination.page_size)

    result = await db.execute(query)
    videos = result.scalars().all()

    return PaginatedResponse(
        items=[VideoGenerationResponse.model_validate(v) for v in videos],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
        pages=(total + pagination.page_size - 1) // pagination.page_size,
    )


@router.post("/generate", response_model=VideoGenerationResponse)
async def generate_video(
    request: VideoGenerationCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    org: Organization = Depends(get_current_organization),
    db: AsyncSession = Depends(get_db)
):
    """Generate a video for a product."""
    # Check usage limits
    if org.monthly_videos_used >= org.monthly_video_limit:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Monthly video limit reached"
        )

    # Get product
    product_result = await db.execute(
        select(Product).where(
            Product.id == request.product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    product = product_result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Get product images
    images_result = await db.execute(
        select(ProductImage).where(ProductImage.product_id == product.id)
    )
    images = [img.url for img in images_result.scalars().all()]

    if not images:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product must have at least one image"
        )

    # Create video record
    video = GeneratedVideo(
        organization_id=current_user.organization_id,
        product_id=product.id,
        title=f"{product.name} Video",
        status="pending",
        quality=request.quality,
        resolution=request.resolution,
        generation_params=request.model_dump(),
    )
    db.add(video)
    await db.commit()
    await db.refresh(video)

    # Create generation request
    gen_request = VideoGenerationRequest(
        product_id=str(product.id),
        organization_id=str(current_user.organization_id),
        quality=request.quality,
        duration=request.duration,
        resolution=request.resolution,
        aspect_ratio=request.aspect_ratio,
        context_type=request.context_type,
        style_preferences=request.style_preferences,
        target_markets=request.target_markets,
        generate_variations=request.generate_variations,
        num_variations=request.num_variations,
        custom_prompt=request.custom_prompt,
    )

    # Queue generation task
    background_tasks.add_task(
        _process_video_generation,
        video.id,
        gen_request,
        product.to_dict(),
        images,
    )

    return video


async def _process_video_generation(
    video_id: uuid.UUID,
    request: VideoGenerationRequest,
    product_data: dict,
    images: list[str]
):
    """Background task to process video generation."""
    from src.core.database import get_db_context

    async with get_db_context() as db:
        # Get video record
        result = await db.execute(
            select(GeneratedVideo).where(GeneratedVideo.id == video_id)
        )
        video = result.scalar_one_or_none()

        if not video:
            return

        try:
            # Update status
            video.status = "processing"
            await db.commit()

            # Generate video
            gen_result = await video_generator.generate_video(
                request, product_data, images
            )

            # Update video record
            video.status = "completed" if gen_result.status == "completed" else "failed"
            video.video_url = gen_result.video_url
            video.thumbnail_url = gen_result.thumbnail_url
            video.duration = gen_result.duration
            video.file_size = gen_result.file_size
            video.prompt_used = gen_result.prompt_used
            video.model_version = gen_result.model_version
            video.generation_cost = gen_result.cost_cents
            video.error_message = gen_result.error_message

            # Update organization usage
            org_result = await db.execute(
                select(Organization).where(
                    Organization.id == uuid.UUID(request.organization_id)
                )
            )
            org = org_result.scalar_one_or_none()
            if org:
                org.monthly_videos_used += 1

            await db.commit()

        except Exception as e:
            video.status = "failed"
            video.error_message = str(e)
            await db.commit()


@router.post("/preview", response_model=VideoPreviewResponse)
async def preview_video(
    request: VideoGenerationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Preview video generation without actually generating."""
    # Get product
    product_result = await db.execute(
        select(Product).where(
            Product.id == request.product_id,
            Product.organization_id == current_user.organization_id
        )
    )
    product = product_result.scalar_one_or_none()

    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )

    # Get images
    images_result = await db.execute(
        select(ProductImage).where(ProductImage.product_id == product.id)
    )
    images = [img.url for img in images_result.scalars().all()]

    # Create generation request
    gen_request = VideoGenerationRequest(
        product_id=str(product.id),
        organization_id=str(current_user.organization_id),
        quality=request.quality,
        duration=request.duration,
        resolution=request.resolution,
        aspect_ratio=request.aspect_ratio,
        context_type=request.context_type,
        style_preferences=request.style_preferences,
        target_markets=request.target_markets,
    )

    # Get preview
    preview = await video_generator.preview_generation(
        gen_request, product.to_dict(), images
    )

    return VideoPreviewResponse(
        prompt_preview=preview["prompt_preview"],
        estimated_cost_cents=preview["estimated_cost_cents"],
        estimated_duration=preview["estimated_duration"],
        resolution=preview["resolution"],
        context_recommendation=preview.get("context_recommendation"),
    )


@router.get("/{video_id}", response_model=VideoGenerationResponse)
async def get_video(
    video_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific video."""
    result = await db.execute(
        select(GeneratedVideo).where(
            GeneratedVideo.id == video_id,
            GeneratedVideo.organization_id == current_user.organization_id
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    return video


@router.post("/{video_id}/approve")
async def approve_video(
    video_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Approve a video for publishing."""
    result = await db.execute(
        select(GeneratedVideo).where(
            GeneratedVideo.id == video_id,
            GeneratedVideo.organization_id == current_user.organization_id
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    video.is_approved = True
    video.approved_by_id = current_user.id
    from datetime import datetime
    video.approved_at = datetime.utcnow()

    await db.commit()

    return {"status": "approved"}


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_video(
    video_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a video."""
    result = await db.execute(
        select(GeneratedVideo).where(
            GeneratedVideo.id == video_id,
            GeneratedVideo.organization_id == current_user.organization_id
        )
    )
    video = result.scalar_one_or_none()

    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video not found"
        )

    await db.delete(video)
    await db.commit()


# Batch Generation
@router.post("/batch", response_model=BatchGenerationResponse)
async def create_batch_generation(
    request: BatchGenerationCreate,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a batch video generation job."""
    # Create job
    job = GenerationJob(
        organization_id=current_user.organization_id,
        created_by_id=current_user.id,
        name=request.name,
        description=request.description,
        status="pending",
        settings=request.settings,
        total_videos=len(request.product_ids),
        priority=request.priority,
    )
    db.add(job)
    await db.commit()
    await db.refresh(job)

    # Queue batch processing
    background_tasks.add_task(
        _process_batch_generation,
        job.id,
        request.product_ids,
        request.settings,
    )

    return job


async def _process_batch_generation(
    job_id: uuid.UUID,
    product_ids: list[uuid.UUID],
    settings: dict
):
    """Background task to process batch generation."""
    # Implementation would process each product
    pass


@router.get("/batch/{job_id}", response_model=BatchGenerationResponse)
async def get_batch_job(
    job_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get batch generation job status."""
    result = await db.execute(
        select(GenerationJob).where(
            GenerationJob.id == job_id,
            GenerationJob.organization_id == current_user.organization_id
        )
    )
    job = result.scalar_one_or_none()

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )

    return job


# Templates
@router.get("/templates/", response_model=list)
async def list_templates(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List video templates."""
    result = await db.execute(
        select(VideoTemplate).where(
            (VideoTemplate.organization_id == current_user.organization_id) |
            (VideoTemplate.is_public == True)
        )
    )
    return result.scalars().all()
