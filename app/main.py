from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import logging
import json
from datetime import datetime
import uuid

from app.core.config import settings
from app.api.v1.api import api_router
from app.core.utils import convert_datetime_to_str
from app.db.base import Base
from app.db.session import engine, async_session_factory
from app.db.init_db import seed_database


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    logger.info("Starting up E-commerce API...")
    
    try:
        logger.info("Initializing database schema...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

        async with async_session_factory() as session:
            await seed_database(session)

        logger.info("Startup complete")

        yield

    except Exception as e:
        logger.error(f"Startup failed: {e}")
        raise

    finally:
        logger.info("Shutting down E-commerce API...")
        await engine.dispose()
        logger.info("Shutdown complete")


# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=settings.DESCRIPTION,
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)


# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle HTTP exceptions with unified response format"""
    logger.error(f"HTTPException handler called: {exc.status_code} - {exc.detail}")
    
    error_data = {
        "success": False,
        "code": exc.status_code,
        "message": exc.detail if isinstance(exc.detail, str) else "请求处理失败",
        "timestamp": datetime.now().isoformat(),
        "request_id": str(uuid.uuid4())[:8],
        "path": str(request.url)
    }
    
    # 确保所有数据都是JSON可序列化的
    safe_error_data = convert_datetime_to_str(error_data)
    
    return JSONResponse(
        status_code=exc.status_code,
        content=safe_error_data
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle validation errors with unified response format"""
    # 安全地处理错误详情 - 确保所有数据都是JSON可序列化的
    details = []
    for error in exc.errors():
        try:
            field = ".".join(str(loc) for loc in error.get("loc", []))
            message = str(error.get("msg", ""))
            # 确保不包含任何复杂对象
            details.append({"field": field, "message": message})
        except Exception:
            # 如果处理单个错误失败，跳过它
            continue
    
    error_data = {
        "success": False,
        "code": 422,
        "message": "请求参数验证失败",
        "timestamp": datetime.now().isoformat(),
        "request_id": str(uuid.uuid4())[:8],
        "details": details
    }
    
    # 确保所有数据都是JSON可序列化的
    safe_error_data = convert_datetime_to_str(error_data)
    
    return JSONResponse(
        status_code=422,
        content=safe_error_data
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions with unified response format"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    error_data = {
        "success": False,
        "code": 500,
        "message": "服务器内部错误，请稍后重试",
        "timestamp": datetime.now().isoformat(),
        "request_id": str(uuid.uuid4())[:8]
    }
    
    # 确保所有数据都是JSON可序列化的
    safe_error_data = convert_datetime_to_str(error_data)
    
    return JSONResponse(
        status_code=500,
        content=safe_error_data
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint with unified response format"""
    try:
        # Detect database type from DATABASE_URL
        db_type = "unknown"
        if settings.DATABASE_URL:
            if "mysql" in settings.DATABASE_URL:
                db_type = "mysql"
            elif "postgresql" in settings.DATABASE_URL:
                db_type = "postgresql"
            elif "sqlite" in settings.DATABASE_URL:
                db_type = "sqlite"
        
        health_data = {
            "status": "healthy",
            "service": settings.PROJECT_NAME,
            "version": settings.VERSION,
            "environment": settings.ENVIRONMENT,
            "database": db_type,
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "success": True,
            "code": 200,
            "message": "服务健康状态正常",
            "data": health_data,
            "timestamp": datetime.now().isoformat(),
            "request_id": str(uuid.uuid4())[:8]
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        
        return {
            "success": False,
            "code": 503,
            "message": "服务健康检查失败",
            "data": {
                "status": "unhealthy",
                "service": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            },
            "timestamp": datetime.now().isoformat(),
            "request_id": str(uuid.uuid4())[:8]
        }




# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "success": True,
        "code": 200,
        "message": "欢迎使用电商API",
        "data": {
            "message": f"Welcome to {settings.PROJECT_NAME}",
            "version": settings.VERSION,
            "description": settings.DESCRIPTION,
            "docs_url": "/docs",
            "openapi_url": f"{settings.API_V1_STR}/openapi.json",
            "health_check": "/health"
        },
        "timestamp": datetime.now().isoformat(),
        "request_id": str(uuid.uuid4())[:8]
    }


# Test endpoint for unified response
@app.get("/test-error")
async def test_error():
    """Test error response"""
    raise HTTPException(status_code=400, detail="这是一个测试错误")


# Include API router
app.include_router(api_router, prefix=settings.API_V1_STR)

# Override OpenAPI to properly show JWT Bearer Auth
def custom_openapi():
    # In development, clear cache to reflect code changes
    if settings.DEBUG:
        app.openapi_schema = None

    if app.openapi_schema:
        return app.openapi_schema

    from fastapi.openapi.utils import get_openapi

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Set JWT Bearer Token as the security scheme
    if "components" not in openapi_schema:
        openapi_schema["components"] = {}

    openapi_schema["components"]["securitySchemes"] = {
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "JWT Bearer Token Authentication. Login to get access_token, then use: Bearer {token}"
        }
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema

app.openapi = custom_openapi


# Additional endpoints for development
if settings.DEBUG:
    @app.get("/debug/info")
    async def debug_info():
        """Debug information (development only)"""
        return {
            "settings": {
                "project_name": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "environment": settings.ENVIRONMENT,
                "debug": settings.DEBUG,
                "api_v1_str": settings.API_V1_STR
            },
            "database_url": settings.DATABASE_URL
        }


# Middleware for request logging (development only)
if settings.DEBUG:
    @app.middleware("http")
    async def log_requests(request: Request, call_next):
        """Log all requests in development mode"""
        logger.info(f"{request.method} {request.url}")
        response = await call_next(request)
        logger.info(f"Response status: {response.status_code}")
        return response
