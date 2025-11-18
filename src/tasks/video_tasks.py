"""
Video generation background tasks.
"""
import uuid
import asyncio
from datetime import datetime, timedelta
from celery import shared_task
import structlog

from src.tasks.celery_app import celery_app
from src.engines.video_generator import VideoGenerationEngine, VideoGenerationRequest

logger = structlog.get_logger()


@celery_app.task(bind=True, max_retries=3)
def generate_video_task(
    self,
    video_id: str,
    request_data: dict,
    product_data: dict,
    images: list[str]
):
    """
    Background task to generate a product video.

    Args:
        video_id: UUID of the video record
        request_data: Video generation request parameters
        product_data: Product information
        images: Product image URLs
    """
    logger.info("starting_video_generation", video_id=video_id)

    try:
        # Run async code in sync context
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            result = loop.run_until_complete(
                _generate_video_async(video_id, request_data, product_data, images)
            )
            return result
        finally:
            loop.close()

    except Exception as e:
        logger.error("video_generation_failed", video_id=video_id, error=str(e))
        # Retry with exponential backoff
        raise self.retry(exc=e, countdown=60 * (2 ** self.request.retries))


async def _generate_video_async(
    video_id: str,
    request_data: dict,
    product_data: dict,
    images: list[str]
):
    """Async helper for video generation."""
    from src.core.database import get_db_context
    from src.models.video import GeneratedVideo
    from src.models.user import Organization
    from sqlalchemy import select

    async with get_db_context() as db:
        # Get video record
        result = await db.execute(
            select(GeneratedVideo).where(GeneratedVideo.id == uuid.UUID(video_id))
        )
        video = result.scalar_one_or_none()

        if not video:
            return {"error": "Video not found"}

        try:
            # Update status
            video.status = "processing"
            video.started_at = datetime.utcnow()
            await db.commit()

            # Create request
            request = VideoGenerationRequest(**request_data)

            # Generate video
            engine = VideoGenerationEngine()
            gen_result = await engine.generate_video(request, product_data, images)

            # Update video record
            video.status = "completed" if gen_result.status == "completed" else "failed"
            video.video_url = gen_result.video_url
            video.thumbnail_url = gen_result.thumbnail_url
            video.duration = gen_result.duration
            video.file_size = gen_result.file_size
            video.prompt_used = gen_result.prompt_used
            video.model_version = gen_result.model_version
            video.generation_cost = gen_result.cost_cents
            video.completed_at = datetime.utcnow()
            video.processing_time_seconds = int(
                (video.completed_at - video.started_at).total_seconds()
            )
            video.error_message = gen_result.error_message

            # Update organization usage
            org_result = await db.execute(
                select(Organization).where(
                    Organization.id == video.organization_id
                )
            )
            org = org_result.scalar_one_or_none()
            if org:
                org.monthly_videos_used += 1

            await db.commit()

            return {
                "video_id": video_id,
                "status": video.status,
                "video_url": video.video_url,
            }

        except Exception as e:
            video.status = "failed"
            video.error_message = str(e)
            video.completed_at = datetime.utcnow()
            await db.commit()
            raise


@celery_app.task
def process_batch_generation(
    job_id: str,
    product_ids: list[str],
    settings: dict
):
    """
    Process a batch video generation job.

    Args:
        job_id: UUID of the generation job
        product_ids: List of product UUIDs
        settings: Generation settings
    """
    logger.info("starting_batch_generation", job_id=job_id, count=len(product_ids))

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(
            _process_batch_async(job_id, product_ids, settings)
        )
    finally:
        loop.close()


async def _process_batch_async(job_id: str, product_ids: list[str], settings: dict):
    """Async helper for batch processing."""
    from src.core.database import get_db_context
    from src.models.video import GenerationJob, GeneratedVideo
    from src.models.product import Product, ProductImage
    from sqlalchemy import select

    async with get_db_context() as db:
        # Get job
        result = await db.execute(
            select(GenerationJob).where(GenerationJob.id == uuid.UUID(job_id))
        )
        job = result.scalar_one_or_none()

        if not job:
            return

        job.status = "processing"
        job.started_at = datetime.utcnow()
        await db.commit()

        completed = 0
        failed = 0

        for product_id in product_ids:
            try:
                # Get product
                prod_result = await db.execute(
                    select(Product).where(Product.id == uuid.UUID(product_id))
                )
                product = prod_result.scalar_one_or_none()

                if not product:
                    failed += 1
                    continue

                # Get images
                img_result = await db.execute(
                    select(ProductImage).where(ProductImage.product_id == product.id)
                )
                images = [img.url for img in img_result.scalars().all()]

                # Queue individual generation
                generate_video_task.delay(
                    video_id=str(uuid.uuid4()),
                    request_data={
                        "product_id": product_id,
                        "organization_id": str(job.organization_id),
                        **settings
                    },
                    product_data=product.to_dict(),
                    images=images
                )

                completed += 1

            except Exception as e:
                logger.error("batch_item_failed", product_id=product_id, error=str(e))
                failed += 1

        # Update job
        job.completed_videos = completed
        job.failed_videos = failed
        job.status = "completed"
        job.completed_at = datetime.utcnow()
        await db.commit()


@celery_app.task
def cleanup_old_jobs():
    """Clean up old generation jobs and temporary files."""
    logger.info("cleaning_up_old_jobs")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(_cleanup_async())
    finally:
        loop.close()


async def _cleanup_async():
    """Async cleanup helper."""
    from src.core.database import get_db_context
    from src.models.video import GenerationJob
    from sqlalchemy import delete

    async with get_db_context() as db:
        # Delete jobs older than 30 days
        cutoff = datetime.utcnow() - timedelta(days=30)

        await db.execute(
            delete(GenerationJob).where(GenerationJob.created_at < cutoff)
        )
        await db.commit()

        logger.info("cleanup_completed")
