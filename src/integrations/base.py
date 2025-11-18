"""
Base integration class for e-commerce platforms.
"""
from abc import ABC, abstractmethod
from typing import Optional
import structlog

logger = structlog.get_logger()


class BaseIntegration(ABC):
    """Abstract base class for e-commerce integrations."""

    def __init__(self, config: dict):
        """Initialize integration with configuration."""
        self.config = config
        self.logger = logger.bind(integration=self.__class__.__name__)

    @abstractmethod
    async def connect(self) -> bool:
        """Establish connection to the platform."""
        pass

    @abstractmethod
    async def disconnect(self):
        """Close connection to the platform."""
        pass

    @abstractmethod
    async def sync_products(self, since: Optional[str] = None) -> dict:
        """
        Sync products from the platform.

        Args:
            since: Optional timestamp to sync only products modified after

        Returns:
            Sync results with counts and any errors
        """
        pass

    @abstractmethod
    async def get_product(self, external_id: str) -> Optional[dict]:
        """Get a single product from the platform."""
        pass

    @abstractmethod
    async def publish_video(
        self,
        product_id: str,
        video_url: str,
        metadata: dict
    ) -> dict:
        """
        Publish a video to a product on the platform.

        Args:
            product_id: External product ID
            video_url: URL of the video to publish
            metadata: Additional video metadata

        Returns:
            Publication result
        """
        pass

    @abstractmethod
    async def get_orders(self, product_ids: list[str]) -> list[dict]:
        """Get orders for products to track conversions."""
        pass

    async def test_connection(self) -> dict:
        """Test the integration connection."""
        try:
            connected = await self.connect()
            return {
                "success": connected,
                "message": "Connection successful" if connected else "Connection failed"
            }
        except Exception as e:
            return {
                "success": False,
                "message": str(e)
            }
