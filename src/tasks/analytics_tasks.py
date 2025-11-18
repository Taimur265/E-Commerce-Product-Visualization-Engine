"""
Analytics aggregation background tasks.
"""
import asyncio
from datetime import datetime, timedelta
from celery import shared_task
import structlog

from src.tasks.celery_app import celery_app

logger = structlog.get_logger()


@celery_app.task
def aggregate_daily_analytics():
    """Aggregate daily analytics for all organizations."""
    logger.info("aggregating_daily_analytics")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(_aggregate_analytics_async())
    finally:
        loop.close()


async def _aggregate_analytics_async():
    """Async helper for analytics aggregation."""
    from src.core.database import get_db_context
    from src.models.analytics import VideoAnalytics, ConversionEvent
    from src.models.video import GeneratedVideo
    from sqlalchemy import select, func

    async with get_db_context() as db:
        yesterday = datetime.utcnow().date() - timedelta(days=1)

        # Get all videos with events from yesterday
        result = await db.execute(
            select(ConversionEvent.video_id)
            .where(
                func.date(ConversionEvent.event_timestamp) == yesterday
            )
            .distinct()
        )
        video_ids = [row[0] for row in result.all()]

        for video_id in video_ids:
            # Count events by type
            events_result = await db.execute(
                select(
                    ConversionEvent.event_type,
                    func.count(ConversionEvent.id),
                    func.sum(ConversionEvent.value)
                )
                .where(
                    ConversionEvent.video_id == video_id,
                    func.date(ConversionEvent.event_timestamp) == yesterday
                )
                .group_by(ConversionEvent.event_type)
            )

            metrics = {row[0]: {"count": row[1], "value": row[2]} for row in events_result.all()}

            # Get video organization
            video_result = await db.execute(
                select(GeneratedVideo).where(GeneratedVideo.id == video_id)
            )
            video = video_result.scalar_one_or_none()

            if not video:
                continue

            # Create or update analytics record
            analytics = VideoAnalytics(
                video_id=video_id,
                organization_id=video.organization_id,
                date=datetime.combine(yesterday, datetime.min.time()),
                period_type="daily",
                views=metrics.get("view", {}).get("count", 0),
                plays=metrics.get("play", {}).get("count", 0),
                add_to_cart=metrics.get("add_to_cart", {}).get("count", 0),
                purchases=metrics.get("purchase", {}).get("count", 0),
                revenue=metrics.get("purchase", {}).get("value", 0) or 0,
            )

            # Calculate rates
            if analytics.views > 0:
                analytics.view_to_cart_rate = analytics.add_to_cart / analytics.views
                analytics.view_to_purchase_rate = analytics.purchases / analytics.views

            db.add(analytics)

        await db.commit()
        logger.info("analytics_aggregation_completed", videos_processed=len(video_ids))


@celery_app.task
def calculate_ab_test_results(test_id: str):
    """
    Calculate A/B test results and statistical significance.

    Args:
        test_id: UUID of the A/B test
    """
    logger.info("calculating_ab_test_results", test_id=test_id)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(_calculate_ab_test_async(test_id))
    finally:
        loop.close()


async def _calculate_ab_test_async(test_id: str):
    """Async helper for A/B test calculation."""
    import uuid
    from src.core.database import get_db_context
    from src.models.analytics import ABTest, ABTestVariant, ConversionEvent
    from sqlalchemy import select, func

    async with get_db_context() as db:
        # Get test
        result = await db.execute(
            select(ABTest).where(ABTest.id == uuid.UUID(test_id))
        )
        test = result.scalar_one_or_none()

        if not test:
            return

        # Get variants
        variants_result = await db.execute(
            select(ABTestVariant).where(ABTestVariant.test_id == test.id)
        )
        variants = variants_result.scalars().all()

        results = []

        for variant in variants:
            # Count impressions and conversions
            impressions_result = await db.execute(
                select(func.count(ConversionEvent.id))
                .where(
                    ConversionEvent.ab_variant_id == variant.id,
                    ConversionEvent.event_type == "view"
                )
            )
            impressions = impressions_result.scalar() or 0

            conversions_result = await db.execute(
                select(func.count(ConversionEvent.id))
                .where(
                    ConversionEvent.ab_variant_id == variant.id,
                    ConversionEvent.event_type == "purchase"
                )
            )
            conversions = conversions_result.scalar() or 0

            # Update variant metrics
            variant.impressions = impressions
            variant.conversions = conversions
            variant.conversion_rate = conversions / impressions if impressions > 0 else 0

            results.append({
                "variant_id": str(variant.id),
                "name": variant.name,
                "impressions": impressions,
                "conversions": conversions,
                "conversion_rate": variant.conversion_rate,
            })

        # Determine winner (simple comparison - use proper stats in production)
        if len(results) >= 2:
            sorted_results = sorted(results, key=lambda x: x["conversion_rate"], reverse=True)
            winner = sorted_results[0]

            # Check if we have enough data
            total_impressions = sum(r["impressions"] for r in results)
            if total_impressions >= test.min_sample_size:
                test.winner_variant_id = uuid.UUID(winner["variant_id"])
                test.status = "completed"

        test.results_summary = {"variants": results}
        await db.commit()


@celery_app.task
def track_conversion_event(
    organization_id: str,
    video_id: str,
    product_id: str,
    event_type: str,
    event_data: dict
):
    """
    Track a conversion event.

    Args:
        organization_id: UUID of the organization
        video_id: UUID of the video
        product_id: UUID of the product
        event_type: Type of event (view, play, add_to_cart, purchase)
        event_data: Additional event data
    """
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(
            _track_event_async(
                organization_id, video_id, product_id, event_type, event_data
            )
        )
    finally:
        loop.close()


async def _track_event_async(
    organization_id: str,
    video_id: str,
    product_id: str,
    event_type: str,
    event_data: dict
):
    """Async helper for event tracking."""
    import uuid
    from src.core.database import get_db_context
    from src.models.analytics import ConversionEvent

    async with get_db_context() as db:
        event = ConversionEvent(
            organization_id=uuid.UUID(organization_id),
            video_id=uuid.UUID(video_id),
            product_id=uuid.UUID(product_id),
            event_type=event_type,
            event_data=event_data,
            event_timestamp=datetime.utcnow(),
            session_id=event_data.get("session_id"),
            source=event_data.get("source"),
            platform=event_data.get("platform"),
            device_type=event_data.get("device_type"),
            country=event_data.get("country"),
            value=event_data.get("value"),
        )
        db.add(event)
        await db.commit()
