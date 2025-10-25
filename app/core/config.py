from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    # Project Information
    PROJECT_NAME: str = "E-commerce API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "FastAPI E-commerce Backend System"
    
    # Lightweight Mode - No external dependencies needed
    
    # JWT Configuration
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # API Configuration
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "sqlite+aiosqlite:///./ecommerce.db"
    
    # CORS Configuration
    BACKEND_CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8080"]
    
    # Pagination
    DEFAULT_PAGE_SIZE: int = 20
    MAX_PAGE_SIZE: int = 100
    
    # Cache TTL (seconds)
    CACHE_TTL_PRODUCT: int = 3600  # 1 hour
    CACHE_TTL_CATEGORY: int = 7200  # 2 hours
    CACHE_TTL_USER: int = 1800  # 30 minutes
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # Ignore extra environment variables


settings = Settings()
