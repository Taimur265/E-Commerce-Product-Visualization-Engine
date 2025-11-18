"""
Shopify integration for product sync and video publishing.
"""
from typing import Optional
import httpx
import structlog

from src.integrations.base import BaseIntegration

logger = structlog.get_logger()


class ShopifyIntegration(BaseIntegration):
    """Integration with Shopify stores."""

    def __init__(self, config: dict):
        """
        Initialize Shopify integration.

        Config should include:
        - store_url: The store URL (e.g., mystore.myshopify.com)
        - access_token: Shopify Admin API access token
        """
        super().__init__(config)
        self.store_url = config.get("store_url", "").rstrip("/")
        self.access_token = config.get("access_token")
        self.api_version = "2024-01"
        self.client: Optional[httpx.AsyncClient] = None

    @property
    def base_url(self) -> str:
        """Get the base API URL."""
        return f"https://{self.store_url}/admin/api/{self.api_version}"

    async def connect(self) -> bool:
        """Establish connection to Shopify."""
        self.client = httpx.AsyncClient(
            headers={
                "X-Shopify-Access-Token": self.access_token,
                "Content-Type": "application/json",
            },
            timeout=30.0,
        )

        # Test connection
        try:
            response = await self.client.get(f"{self.base_url}/shop.json")
            return response.status_code == 200
        except Exception as e:
            self.logger.error("connection_failed", error=str(e))
            return False

    async def disconnect(self):
        """Close connection to Shopify."""
        if self.client:
            await self.client.aclose()
            self.client = None

    async def sync_products(self, since: Optional[str] = None) -> dict:
        """Sync products from Shopify."""
        if not self.client:
            await self.connect()

        products = []
        errors = []
        page_info = None

        try:
            while True:
                # Build URL
                url = f"{self.base_url}/products.json"
                params = {"limit": 250}

                if since:
                    params["updated_at_min"] = since
                if page_info:
                    params["page_info"] = page_info

                response = await self.client.get(url, params=params)

                if response.status_code != 200:
                    errors.append({
                        "type": "api_error",
                        "status": response.status_code,
                        "message": response.text
                    })
                    break

                data = response.json()
                page_products = data.get("products", [])

                # Transform to internal format
                for product in page_products:
                    transformed = self._transform_product(product)
                    products.append(transformed)

                # Check for next page
                link_header = response.headers.get("link", "")
                if 'rel="next"' in link_header:
                    # Extract page_info from link header
                    page_info = self._extract_page_info(link_header)
                else:
                    break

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
        """Get a single product from Shopify."""
        if not self.client:
            await self.connect()

        try:
            response = await self.client.get(
                f"{self.base_url}/products/{external_id}.json"
            )

            if response.status_code == 200:
                data = response.json()
                return self._transform_product(data.get("product", {}))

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
        """Publish a video to a Shopify product."""
        if not self.client:
            await self.connect()

        try:
            # Create media for the product
            payload = {
                "media": {
                    "original_source": video_url,
                    "media_content_type": "VIDEO",
                    "alt": metadata.get("alt_text", "Product video"),
                }
            }

            response = await self.client.post(
                f"{self.base_url}/products/{product_id}/media.json",
                json=payload
            )

            if response.status_code in [200, 201]:
                return {
                    "success": True,
                    "media_id": response.json().get("media", {}).get("id"),
                }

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
            # Get recent orders
            response = await self.client.get(
                f"{self.base_url}/orders.json",
                params={"status": "any", "limit": 250}
            )

            if response.status_code == 200:
                data = response.json()
                for order in data.get("orders", []):
                    # Check if order contains any of the products
                    for item in order.get("line_items", []):
                        if str(item.get("product_id")) in product_ids:
                            orders.append({
                                "order_id": order.get("id"),
                                "product_id": item.get("product_id"),
                                "quantity": item.get("quantity"),
                                "price": item.get("price"),
                                "created_at": order.get("created_at"),
                            })

        except Exception as e:
            self.logger.error("get_orders_failed", error=str(e))

        return orders

    def _transform_product(self, shopify_product: dict) -> dict:
        """Transform Shopify product to internal format."""
        # Get first variant for pricing
        variants = shopify_product.get("variants", [])
        first_variant = variants[0] if variants else {}

        # Get images
        images = []
        for img in shopify_product.get("images", []):
            images.append({
                "url": img.get("src"),
                "position": img.get("position", 0),
                "alt_text": img.get("alt"),
            })

        return {
            "external_id": str(shopify_product.get("id")),
            "sku": first_variant.get("sku", ""),
            "name": shopify_product.get("title", ""),
            "description": shopify_product.get("body_html", ""),
            "price": float(first_variant.get("price", 0)),
            "compare_at_price": float(first_variant.get("compare_at_price") or 0),
            "vendor": shopify_product.get("vendor"),
            "product_type": shopify_product.get("product_type"),
            "tags": shopify_product.get("tags", "").split(", "),
            "images": images,
            "variants": [
                {
                    "id": v.get("id"),
                    "sku": v.get("sku"),
                    "price": v.get("price"),
                    "inventory_quantity": v.get("inventory_quantity"),
                }
                for v in variants
            ],
            "created_at": shopify_product.get("created_at"),
            "updated_at": shopify_product.get("updated_at"),
        }

    def _extract_page_info(self, link_header: str) -> Optional[str]:
        """Extract page_info from link header for pagination."""
        # Parse link header to get page_info
        parts = link_header.split(",")
        for part in parts:
            if 'rel="next"' in part:
                # Extract URL and get page_info param
                url_part = part.split(";")[0].strip().strip("<>")
                if "page_info=" in url_part:
                    return url_part.split("page_info=")[1].split("&")[0]
        return None
