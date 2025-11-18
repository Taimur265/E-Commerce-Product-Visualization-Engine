"""
WooCommerce integration for product sync and video publishing.
"""
from typing import Optional
import httpx
import structlog
from base64 import b64encode

from src.integrations.base import BaseIntegration

logger = structlog.get_logger()


class WooCommerceIntegration(BaseIntegration):
    """Integration with WooCommerce stores."""

    def __init__(self, config: dict):
        """
        Initialize WooCommerce integration.

        Config should include:
        - store_url: The store URL
        - consumer_key: WooCommerce REST API consumer key
        - consumer_secret: WooCommerce REST API consumer secret
        """
        super().__init__(config)
        self.store_url = config.get("store_url", "").rstrip("/")
        self.consumer_key = config.get("consumer_key")
        self.consumer_secret = config.get("consumer_secret")
        self.client: Optional[httpx.AsyncClient] = None

    @property
    def base_url(self) -> str:
        """Get the base API URL."""
        return f"{self.store_url}/wp-json/wc/v3"

    async def connect(self) -> bool:
        """Establish connection to WooCommerce."""
        # Create auth header
        credentials = b64encode(
            f"{self.consumer_key}:{self.consumer_secret}".encode()
        ).decode()

        self.client = httpx.AsyncClient(
            headers={
                "Authorization": f"Basic {credentials}",
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

        # Test connection
        try:
            response = await self.client.get(f"{self.base_url}/system_status")
            return response.status_code == 200
        except Exception as e:
            self.logger.error("connection_failed", error=str(e))
            return False

    async def disconnect(self):
        """Close connection to WooCommerce."""
        if self.client:
            await self.client.aclose()
            self.client = None

    async def sync_products(self, since: Optional[str] = None) -> dict:
        """Sync products from WooCommerce."""
        if not self.client:
            await self.connect()

        products = []
        errors = []
        page = 1
        per_page = 100

        try:
            while True:
                params = {
                    "page": page,
                    "per_page": per_page,
                }

                if since:
                    params["modified_after"] = since

                response = await self.client.get(
                    f"{self.base_url}/products",
                    params=params
                )

                if response.status_code != 200:
                    errors.append({
                        "type": "api_error",
                        "status": response.status_code,
                        "message": response.text
                    })
                    break

                data = response.json()
                if not data:
                    break

                # Transform products
                for product in data:
                    transformed = self._transform_product(product)
                    products.append(transformed)

                # Check if there are more pages
                total_pages = int(response.headers.get("X-WP-TotalPages", 1))
                if page >= total_pages:
                    break

                page += 1

            return {
                "success": len(errors) == 0,
                "total": len(products),
                "products": products,
                "errors": errors,
            }

        except Exception as e:
            self.logger.error("sync_failed", error=str(e))
            return {
                "success": False,
                "total": len(products),
                "products": products,
                "errors": [{"type": "exception", "message": str(e)}],
            }

    async def get_product(self, external_id: str) -> Optional[dict]:
        """Get a single product from WooCommerce."""
        if not self.client:
            await self.connect()

        try:
            response = await self.client.get(
                f"{self.base_url}/products/{external_id}"
            )

            if response.status_code == 200:
                return self._transform_product(response.json())

            return None

        except Exception as e:
            self.logger.error("get_product_failed", error=str(e))
            return None

    async def publish_video(
        self,
        product_id: str,
        video_url: str,
        metadata: dict
    ) -> dict:
        """
        Publish a video to a WooCommerce product.

        WooCommerce doesn't have native video support, so we add it
        to the product description or as a meta field.
        """
        if not self.client:
            await self.connect()

        try:
            # Get current product
            response = await self.client.get(
                f"{self.base_url}/products/{product_id}"
            )

            if response.status_code != 200:
                return {"success": False, "error": "Product not found"}

            product = response.json()

            # Add video embed to description
            video_embed = f'<video width="100%" controls><source src="{video_url}" type="video/mp4"></video>'

            # Update product
            update_data = {
                "meta_data": [
                    {
                        "key": "_product_video_url",
                        "value": video_url
                    },
                    {
                        "key": "_product_video_thumbnail",
                        "value": metadata.get("thumbnail_url", "")
                    }
                ]
            }

            response = await self.client.put(
                f"{self.base_url}/products/{product_id}",
                json=update_data
            )

            if response.status_code == 200:
                return {"success": True}

            return {
                "success": False,
                "error": response.text,
            }

        except Exception as e:
            self.logger.error("publish_video_failed", error=str(e))
            return {
                "success": False,
                "error": str(e),
            }

    async def get_orders(self, product_ids: list[str]) -> list[dict]:
        """Get orders containing specified products."""
        if not self.client:
            await self.connect()

        orders = []

        try:
            response = await self.client.get(
                f"{self.base_url}/orders",
                params={"per_page": 100, "status": "completed"}
            )

            if response.status_code == 200:
                data = response.json()
                for order in data:
                    for item in order.get("line_items", []):
                        if str(item.get("product_id")) in product_ids:
                            orders.append({
                                "order_id": order.get("id"),
                                "product_id": item.get("product_id"),
                                "quantity": item.get("quantity"),
                                "price": item.get("total"),
                                "created_at": order.get("date_created"),
                            })

        except Exception as e:
            self.logger.error("get_orders_failed", error=str(e))

        return orders

    def _transform_product(self, woo_product: dict) -> dict:
        """Transform WooCommerce product to internal format."""
        # Get images
        images = []
        for img in woo_product.get("images", []):
            images.append({
                "url": img.get("src"),
                "position": img.get("position", 0),
                "alt_text": img.get("alt"),
            })

        return {
            "external_id": str(woo_product.get("id")),
            "sku": woo_product.get("sku", ""),
            "name": woo_product.get("name", ""),
            "description": woo_product.get("description", ""),
            "short_description": woo_product.get("short_description", ""),
            "price": float(woo_product.get("price") or 0),
            "regular_price": float(woo_product.get("regular_price") or 0),
            "sale_price": float(woo_product.get("sale_price") or 0),
            "categories": [
                cat.get("name") for cat in woo_product.get("categories", [])
            ],
            "tags": [
                tag.get("name") for tag in woo_product.get("tags", [])
            ],
            "images": images,
            "attributes": woo_product.get("attributes", []),
            "stock_quantity": woo_product.get("stock_quantity"),
            "weight": woo_product.get("weight"),
            "dimensions": woo_product.get("dimensions", {}),
            "created_at": woo_product.get("date_created"),
            "updated_at": woo_product.get("date_modified"),
        }
