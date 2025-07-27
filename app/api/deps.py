from typing import Optional, Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.security import verify_password
from app.models.user import User

# Conditional imports based on mock mode
if settings.USE_MOCK_DB:
    from app.mock.session import get_db
    from app.mock.redis_client import mock_redis_client as redis_client
    from app.mock.dao.user import mock_user_dao as user_dao
else:
    from app.db.session import get_db
    from app.core.redis_client import redis_client
    from app.dao.user import user_dao

basic_auth = HTTPBasic()


async def get_current_user(
    credentials: HTTPBasicCredentials = Depends(basic_auth),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Get current authenticated user using HTTP Basic Auth"""
    import logging
    logger = logging.getLogger(__name__)
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Basic"},
    )
    
    try:
        logger.info(f"Basic Auth attempt: username={credentials.username}")
        
        # Get user by username
        user = await user_dao.get_by_username(db, credentials.username)
        if user is None:
            logger.warning(f"User not found: {credentials.username}")
            raise credentials_exception
        
        logger.info(f"User found: {user.username}, role: {user.role}")
        
        # Verify password
        if not verify_password(credentials.password, user.hashed_password):
            logger.warning(f"Password verification failed for user: {credentials.username}")
            raise credentials_exception
        
        # Check if user is active
        if not user.is_active:
            logger.warning(f"User is inactive: {credentials.username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user"
            )
        
        logger.info(f"Authentication successful for user: {credentials.username}")
        return user
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Authentication error: {e}")
        raise credentials_exception


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current active user (alias for clarity)"""
    return current_user


async def get_current_admin_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """Get current user and verify admin role"""
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions"
        )
    return current_user


async def get_optional_current_user(
    credentials: Optional[HTTPBasicCredentials] = Depends(
        HTTPBasic(auto_error=False)
    ),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    if not credentials:
        return None
    
    try:
        # Get user by username
        user = await user_dao.get_by_username(db, credentials.username)
        if user is None:
            return None
        
        # Verify password
        if not verify_password(credentials.password, user.hashed_password):
            return None
        
        # Check if user is active
        if not user.is_active:
            return None
        
        return user
    
    except Exception:
        return None


def require_roles(*allowed_roles: str):
    """Decorator factory for role-based access control"""
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {', '.join(allowed_roles)}"
            )
        return current_user
    return role_checker


# Convenience dependencies for specific roles
require_admin = require_roles("admin")
require_user_or_admin = require_roles("user", "admin")


async def get_redis_client():
    """Get Redis client dependency"""
    if not redis_client.redis:
        await redis_client.connect()
    return redis_client


class CommonQueryParams:
    """Common query parameters for pagination and sorting"""
    def __init__(
        self,
        skip: int = 0,
        limit: int = 20,
        sort_by: Optional[str] = None,
        sort_order: Optional[str] = "desc"
    ):
        self.skip = skip
        self.limit = min(limit, 100)  # Limit maximum page size
        self.sort_by = sort_by
        self.sort_order = sort_order.lower() if sort_order else "desc"


def get_pagination_params(
    skip: int = 0,
    limit: int = 20
) -> dict:
    """Get pagination parameters"""
    return {
        "skip": skip,
        "limit": min(limit, 100)  # Limit maximum page size
    }


def get_sorting_params(
    sort_by: Optional[str] = None,
    sort_order: Optional[str] = "desc"
) -> dict:
    """Get sorting parameters"""
    return {
        "sort_by": sort_by,
        "sort_order": sort_order.lower() if sort_order else "desc"
    }