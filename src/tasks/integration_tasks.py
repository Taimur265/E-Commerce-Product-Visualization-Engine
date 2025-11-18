"""
Integration sync background tasks.
"""
import uuid
import asyncio
from datetime import datetime
from celery import shared_task
import structlog

from src.tasks.celery_app import celery_app

logger = structlog.get_logger()


@celery_app.task
def sync_integration(integration_id: str):
    """
    Sync products from an e-commerce integration.

    Args:
        integration_id: UUID of the integration
    """
    logger.info("syncing_integration", integration_id=integration_id)

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(_sync_integration_async(integration_id))
    finally:
        loop.close()


async def _sync_integration_async(integration_id: str):
    """Async helper for integration sync."""
    from src.core.database import get_db_context
    from src.models.integration import PlatformIntegration, IntegrationSync
    from src.models.product import Product, ProductImage
    from src.integrations.shopify import ShopifyIntegration
    from src.integrations.woocommerce import WooCommerceIntegration
    from sqlalchemy import select

    async with get_db_context() as db:
        # Get integration
        result = await db.execute(
            select(PlatformIntegration).where(
                PlatformIntegration.id == uuid.UUID(integration_id)
            )
        )
        integration = result.scalar_one_or_none()

        if not integration:
            return

        # Create sync record
        sync = IntegrationSync(
            integration_id=integration.id,
            sync_type="incremental",
            status="in_progress",
            started_at=datetime.utcnow(),
            triggered_by="scheduled",
        )
        db.add(sync)
        await db.commit()

        try:
            # Get appropriate integration class
            if integration.platform_type.value == "shopify":
                client = ShopifyIntegration({
                    "store_url": integration.store_url,
                    "access_token": integration.access_token,
                })
            elif integration.platform_type.value == "woocommerce":
                client = WooCommerceIntegration({
                    "store_url": integration.store_url,
                    "consumer_key": integration.api_key,
                    "consumer_secret": integration.api_secret,
                })
            else:
                raise ValueError(f"Unsupported platform: {integration.platform_type}")

            # Sync products
            since = integration.last_sync_at.isoformat() if integration.last_sync_at else None
            result = await client.sync_products(since=since)

            # Process synced products
            created = 0
            updated = 0
            failed = 0

            for product_data in result.get("products", []):
                try:
                    # Check if product exists
                    existing = await db.execute(
                        select(Product).where(
                            Product.organization_id == integration.organization_id,
                            Product.external_id == product_data["external_id"]
                        )
                    )
                    product = existing.scalar_one_or_none()

                    if product:
                        # Update existing
                        for key in ["name", "description", "price", "sku"]:
                            if key in product_data:
                                setattr(product, key, product_data[key])
                        updated += 1
                    else:
                        # Create new
                        product = Product(
                            organization_id=integration.organization_id,
                            external_id=product_data["external_id"],
                            sku=product_data.get("sku", ""),
                            name=product_data["name"],
                            description=product_data.get("description", ""),
                            price=product_data.get("price"),
                            tags=product_data.get("tags", []),
                        )
                        db.add(product)
                        await db.flush()
                        created += 1

                    # Sync images
                    for img_data in product_data.get("images", []):
                        existing_img = await db.execute(
                            select(ProductImage).where(
                                ProductImage.product_id == product.id,
                                ProductImage.url == img_data["url"]
                            )
                        )
                        if not existing_img.scalar_one_or_none():
                            image = ProductImage(
                                product_id=product.id,
                                url=img_data["url"],
                                filename=img_data["url"].split("/")[-1],
                                position=img_data.get("position", 0),
                                alt_text=img_data.get("alt_text"),
                            )
                            db.add(image)

                except Exception as e:
                    logger.error("product_sync_failed", error=str(e))
                    failed += 1

            # Update sync record
            sync.status = "completed"
            sync.completed_at = datetime.utcnow()
            sync.items_processed = len(result.get("products", []))
            sync.items_created = created
            sync.items_updated = updated
            sync.items_failed = failed
            sync.errors = result.get("errors", [])

            # Update integration
            integration.last_sync_at = datetime.utcnow()
            integration.products_synced += created

            await db.commit()
            await client.disconnect()

        except Exception as e:
            sync.status = "failed"
            sync.completed_at = datetime.utcnow()
            sync.errors = [{"type": "exception", "message": str(e)}]
            await db.commit()
            raise


@celery_app.task
def sync_all_integrations():
    """Sync all active integrations."""
    logger.info("syncing_all_integrations")

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(_sync_all_async())
    finally:
        loop.close()


async def _sync_all_async():
    """Async helper to sync all integrations."""
    from src.core.database import get_db_context
    from src.models.integration import PlatformIntegration
    from sqlalchemy import select

    async with get_db_context() as db:
        result = await db.execute(
            select(PlatformIntegration).where(
                PlatformIntegration.is_active == True,
                PlatformIntegration.auto_sync_products == True
            )
        )
        integrations = result.scalars().all()

        for integration in integrations:
            sync_integration.delay(str(integration.id))


@celery_app.task
def publish_video_to_platform(
    integration_id: str,
    product_external_id: str,
    video_url: str,
    metadata: dict
):
    """
    Publish a video to an e-commerce platform.

    Args:
        integration_id: UUID of the integration
        product_external_id: External product ID on the platform
        video_url: URL of the video to publish
        metadata: Video metadata
    """
    logger.info(
        "publishing_video",
        integration_id=integration_id,
        product_id=product_external_id
    )

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    try:
        loop.run_until_complete(
            _publish_video_async(integration_id, product_external_id, video_url, metadata)
        )
    finally:
        loop.close()


async def _publish_video_async(
    integration_id: str,
    product_external_id: str,
    video_url: str,
    metadata: dict
):
    """Async helper for video publishing."""
    from src.core.database import get_db_context
    from src.models.integration import PlatformIntegration
    from src.integrations.shopify import ShopifyIntegration
    from src.integrations.woocommerce import WooCommerceIntegration
    from sqlalchemy import select

    async with get_db_context() as db:
        result = await db.execute(
            select(PlatformIntegration).where(
                PlatformIntegration.id == uuid.UUID(integration_id)
            )
        )
        integration = result.scalar_one_or_none()

        if not integration:
            return

        # Get client
        if integration.platform_type.value == "shopify":
            client = ShopifyIntegration({
                "store_url": integration.store_url,
                "access_token": integration.access_token,
            })
        elif integration.platform_type.value == "woocommerce":
            client = WooCommerceIntegration({
                "store_url": integration.store_url,
                "consumer_key": integration.api_key,
                "consumer_secret": integration.api_secret,
            })
        else:
            return

        # Publish
        result = await client.publish_video(product_external_id, video_url, metadata)
        await client.disconnect()

        return result
