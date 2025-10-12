# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a lightweight e-commerce API built with FastAPI that uses in-memory storage instead of external databases. The project is designed for quick deployment and testing without external dependencies like MySQL or Redis.

**Key Features:**
- 17 core e-commerce API endpoints
- JWT authentication with HTTP Basic Auth in OpenAPI docs
- In-memory data storage (non-persistent)
- Pre-loaded test data with admin/demo accounts
- Docker containerization support

## Common Development Commands

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment configuration
cp .env.example .env

# Run development server
uvicorn app.main:app --host 0.0.0.0 --port 9099 --reload
```

### Testing
```bash
# Run all tests
python -m pytest tests/ -v

# Run specific test categories
python -m pytest tests/ -m "auth" -v
python -m pytest tests/ -m "products" -v
python -m pytest tests/ -m "cart" -v

# Run individual test files
python -m pytest tests/test_auth.py -v
python tests/test_api.py  # Alternative direct execution
```

### Docker Deployment
```bash
# Quick deployment (recommended)
./deploy.sh

# Manual Docker commands
docker compose build
docker compose up -d
docker compose logs -f
docker compose down
```

## Architecture Overview

### Core Components

**FastAPI Application (`app/main.py`)**
- Main application entry point with lifespan management
- Global exception handlers with unified JSON response format
- CORS middleware and HTTP Basic Auth security scheme override
- Health check endpoint at `/health`

**Mock Data Layer (`app/mock/`)**
- `database.py`: In-memory database with pre-loaded test data
- `redis_client.py`: Mock Redis client for caching simulation
- `dao/`: Data Access Objects for different entities (cart, product, etc.)

**API Structure (`app/api/v1/endpoints/`)**
- Modular endpoint files: `auth.py`, `users.py`, `products.py`, `categories.py`, `cart.py`, `orders.py`
- All endpoints use unified response format with success/error status
- HTTP Basic Authentication for OpenAPI documentation

**Data Models**
- `app/models/`: Database models (for reference, not used with mock storage)
- `app/schemas/`: Pydantic schemas for request/response validation

### Authentication System

- **Mock Implementation**: Uses in-memory user store instead of database
- **Pre-configured Accounts**:
  - Admin: username `admin`, password `admin123`
  - Demo user: username `demo`, password `demo123`
- **JWT Tokens**: Standard JWT with configurable expiration
- **OpenAPI Integration**: HTTP Basic Auth in Swagger UI (username:password)

### Data Storage Architecture

The application uses a mock database (`MockDB` class) that simulates a real database:
- In-memory dictionaries for users, products, categories, orders, carts
- Auto-incrementing ID counters for each entity type
- Pre-loaded test data for immediate functionality
- Non-persistent (resets on restart)

### Configuration

**Environment Variables** (`.env` file):
- `SECRET_KEY`: JWT signing key
- `ENVIRONMENT`: development/production
- `DEBUG`: Enable debug features and request logging
- `API_V1_STR`: API version prefix (default: `/api/v1`)

**Important Settings** (`app/core/config.py`):
- Default pagination: 20 items, max 100
- Cache TTL settings (simulated in mock mode)
- CORS origins configuration

## Testing Strategy

Tests are organized by functionality with pytest markers:
- `health`: Health check and basic service tests
- `auth`: Authentication and authorization
- `products`, `categories`, `cart`, `orders`, `users`: Feature-specific tests

Test configuration in `tests/pytest.ini` includes logging setup and marker definitions.

## Deployment Notes

- **Port**: Application runs on port 9099
- **Health Check**: `/health` endpoint for monitoring
- **API Documentation**: `/docs` (Swagger UI) and `/redoc`
- **Docker**: Single container deployment with health checks
- **No External Dependencies**: Completely self-contained

## Development Workflow

1. **Local Setup**: Use `uvicorn` with `--reload` for development
2. **Testing**: Run pytest with appropriate markers for the feature being developed
3. **Container Testing**: Use `./deploy.sh` for full deployment testing
4. **API Testing**: Use Swagger UI at `/docs` with pre-configured accounts

## Important Implementation Details

- All API responses follow a unified format with `success`, `code`, `message`, `data`, and `timestamp` fields
- DateTime serialization is handled by `app/core/utils.py`
- The mock database automatically creates relationships (e.g., user carts, order items)
- Authentication tokens are required for most endpoints except registration and health checks