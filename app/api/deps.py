from typing import Optional, Generator
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import settings
from app.core.security import verify_token
from app.models.user import User

# Lightweight mode imports
from app.core.deps_loader import get_user_repository
from app.repositories.user import UserRepository

bearer_auth = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_auth),
    user_repo: UserRepository = Depends(get_user_repository),
) -> User:
    """Get current authenticated user using JWT Bearer Token"""
    import logging
    logger = logging.getLogger(__name__)

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        if credentials is None:
            logger.warning("No credentials provided")
            raise credentials_exception

        # Get token from credentials
        token = credentials.credentials
        logger.info(f"Bearer Token authentication attempt")

        # Verify JWT token
        payload = verify_token(token)
        if payload is None:
            logger.warning("Token verification failed")
            raise credentials_exception

        # Extract user info from token
        user_id: int = int(payload.get("sub"))
        username: str = payload.get("username")

        if user_id is None or username is None:
            logger.warning("Invalid token payload")
            raise credentials_exception

        logger.info(f"Token valid for user: {username}")

        # Get user from database
        user = await user_repo.get_by_id(user_id)
        if user is None:
            logger.warning(f"User not found: {username}")
            raise credentials_exception

        # Check if user is active
        if not user.is_active:
            logger.warning(f"User is inactive: {username}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Inactive user"
            )

        logger.info(f"Authentication successful for user: {username}")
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
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(
        HTTPBearer(auto_error=False)
    ),
    user_repo: UserRepository = Depends(get_user_repository),
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    if not credentials:
        return None

    try:
        # Get token from credentials
        token = credentials.credentials

        # Verify JWT token
        payload = verify_token(token)
        if payload is None:
            return None

        # Extract user info from token
        user_id: int = int(payload.get("sub"))
        if user_id is None:
            return None

        # Get user from database
        user = await user_repo.get_by_id(user_id)
        if user is None:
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
    raise RuntimeError("Redis support has been removed in SQLite mode")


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
