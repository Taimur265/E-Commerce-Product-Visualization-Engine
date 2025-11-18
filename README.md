# E-Commerce Product Visualization Engine

AI-powered platform that transforms static product images into dynamic product videos showing items in use, from multiple angles, in various contexts, and with realistic interactions.

## Overview

This platform addresses a fundamental challenge in e-commerce: the inability of static images to convey how products actually look, feel, and function in real-world use. Video content dramatically improves conversion rates, with some studies showing increases of 80% or more.

### Key Features

- **Product Intelligence Engine**: Analyzes product data to understand characteristics and visualization requirements
- **Image Analysis System**: Extracts visual features like colors, textures, and composition
- **Context Recommendation**: Suggests appropriate lifestyle settings based on product type
- **Physics Simulation**: Provides realistic material behavior (fabric draping, liquid flow, etc.)
- **Dynamic Camera Planning**: Creates cinematic shot sequences that highlight product features
- **A/B Testing**: Generate variations to optimize for conversions
- **Multi-Market Adaptation**: Adapts videos for different cultural markets
- **E-commerce Integrations**: Sync with Shopify, WooCommerce, and more

## Quick Start

### Using Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/your-org/ecommerce-product-visualization.git
cd ecommerce-product-visualization

# Copy environment file
cp .env.example .env
# Edit .env with your configuration

# Start all services
docker-compose up -d

# Access the API
open http://localhost:8000/docs
```

### Manual Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -e .

# Set up environment
cp .env.example .env

# Start the server
uvicorn src.main:app --reload
```

## API Usage

### Authentication

```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "securepassword",
    "organization_name": "My Store"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -d "username=user@example.com&password=securepassword"
```

### Products

```bash
# Create product
curl -X POST http://localhost:8000/api/v1/products \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "sku": "PROD-001",
    "name": "Premium Leather Jacket",
    "price": 299.99,
    "materials": ["leather"]
  }'

# Analyze product for video generation
curl -X POST http://localhost:8000/api/v1/products/{id}/analyze \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Video Generation

```bash
# Generate video
curl -X POST http://localhost:8000/api/v1/videos/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": "uuid-here",
    "quality": "standard",
    "duration": 15,
    "generate_variations": true
  }'
```

## Core Engines

| Engine | Description |
|--------|-------------|
| Product Intelligence | Analyzes products to determine visualization requirements |
| Image Analysis | Extracts colors, textures, and composition from images |
| Context Recommendation | Suggests lifestyle settings and environments |
| Physics Simulation | Provides realistic material behavior parameters |
| Angle Orchestrator | Plans camera movements and shot sequences |
| Variation Generator | Creates A/B test variations |
| Lifestyle Integration | Composites products into lifestyle scenes |
| Market Adaptation | Adapts content for different cultural markets |

## Video Quality Tiers

| Tier | Duration | Resolution | Base Cost |
|------|----------|------------|-----------|
| Basic | 10s | 720p | $1.00 |
| Standard | 20s | 1080p | $2.50 |
| Premium | 30s | 4K | $5.00 |

## E-commerce Integrations

- **Shopify**: Full product sync and video publishing
- **WooCommerce**: Product import and video metadata
- **Coming Soon**: Magento, BigCommerce, Amazon, eBay

## Development

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Code formatting
black src tests
isort src tests
```

## Deployment

The platform includes Docker configuration for production deployment:

- **API Server**: FastAPI application
- **Workers**: Celery workers for video generation, integrations, analytics
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Monitoring**: Flower for Celery monitoring

## License

MIT License
