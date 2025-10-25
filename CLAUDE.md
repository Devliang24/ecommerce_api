# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a lightweight e-commerce API built with FastAPI using an async SQLite backend via SQLAlchemy. The project is designed for quick deployment and testing without external dependencies like MySQL or Redis.

**Key Features:**
- 17 core e-commerce API endpoints
- JWT authentication with Bearer tokens (Swagger UI supports interactive auth)
- SQLite persistent storage (single-file database)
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
python -m pytest tests/test_products.py -v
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

**Data Layer (`app/db/` + `app/repositories/`)**
- `db/models/`: SQLAlchemy ORM models
- `db/session.py`: Async engine + session factory (SQLite)
- `db/init_db.py`: Schema creation & seed data
- `repositories/`: Async repositories wrapping database access

**API Structure (`app/api/v1/endpoints/`)**
- Modular endpoint files: `auth.py`, `users.py`, `products.py`, `categories.py`, `cart.py`, `orders.py`
- All endpoints use unified response format with success/error status
- HTTP Basic Authentication for OpenAPI documentation

**Data Models**
- `app/models/`: Lightweight dataclasses for response formatting
- `app/schemas/`: Pydantic schemas for request/response validation

### Authentication System

- **Repository Implementation**: Users stored in SQLite, accessed via repositories
- **Pre-configured Accounts**:
  - Admin: username `admin`, password `admin123`
  - Demo user: username `demo`, password `demo123`
- **JWT Tokens**: Standard JWT with configurable expiration
- **OpenAPI Integration**: Use the “Authorize” button with `Bearer <token>` obtained from `/auth/login`

### Data Storage Architecture

The application uses SQLite with SQLAlchemy’s async engine:
- Single `ecommerce.db` file adjacent to the app
- Full relational schema for users, products, categories, carts, orders
- Seed data loaded on startup via `seed_database`
- Supports async queries through repositories

### Configuration

**Environment Variables** (`.env` file):
- `SECRET_KEY`: JWT signing key
- `DATABASE_URL`: SQLite connection string (default `sqlite+aiosqlite:///./ecommerce.db`)
- `ENVIRONMENT`: development/production
- `DEBUG`: Enable debug features and request logging
- `API_V1_STR`: API version prefix (default: `/api/v1`)

**Important Settings** (`app/core/config.py`):
- Default pagination: 20 items, max 100
- SQLite database URL + debug flag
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
- Repository layer encapsulates relationships (e.g., eager loading order items/products)
- Authentication tokens are required for most endpoints except registration and health checks
