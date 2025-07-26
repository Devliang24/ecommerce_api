from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.dao.base import BaseDAO
from app.models.user import User
from app.core.config import settings
from app.core.security import get_password_hash, verify_password


class UserDAO(BaseDAO[User]):
    def __init__(self):
        super().__init__(
            model_class=User,
            cache_prefix="user",
            cache_ttl=settings.CACHE_TTL_USER
        )
    
    async def _apply_filters(self, query, **filters):
        """Apply filters to user query"""
        if "role" in filters and filters["role"]:
            query = query.where(User.role == filters["role"])
        
        if "is_active" in filters and filters["is_active"] is not None:
            query = query.where(User.is_active == filters["is_active"])
        
        if "search" in filters and filters["search"]:
            search_term = f"%{filters['search']}%"
            query = query.where(
                or_(
                    User.username.ilike(search_term),
                    User.email.ilike(search_term),
                    User.full_name.ilike(search_term)
                )
            )
        
        return query
    
    async def get_by_username(self, db: AsyncSession, username: str) -> Optional[User]:
        """Get user by username with caching"""
        cache_key = self._get_cache_key(f"username:{username}")
        
        # Try cache first
        cached_user = await self._get_from_cache(cache_key)
        if cached_user:
            return cached_user
        
        # Fallback to database
        result = await db.execute(
            select(User).where(User.username == username)
        )
        user = result.scalar_one_or_none()
        
        # Cache the result
        if user:
            await self._set_cache(cache_key, user)
        
        return user
    
    async def get_by_email(self, db: AsyncSession, email: str) -> Optional[User]:
        """Get user by email with caching"""
        cache_key = self._get_cache_key(f"email:{email}")
        
        # Try cache first
        cached_user = await self._get_from_cache(cache_key)
        if cached_user:
            return cached_user
        
        # Fallback to database
        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        # Cache the result
        if user:
            await self._set_cache(cache_key, user)
        
        return user
    
    async def create_user(self, db: AsyncSession, user_data: Dict[str, Any]) -> User:
        """Create new user with password hashing"""
        # Hash the password
        if "password" in user_data:
            user_data["hashed_password"] = get_password_hash(user_data.pop("password"))
        
        # Create user
        user = await self.create(db, user_data)
        
        # Invalidate username and email caches
        await self._delete_cache(self._get_cache_key(f"username:{user.username}"))
        await self._delete_cache(self._get_cache_key(f"email:{user.email}"))
        
        return user
    
    async def authenticate(self, db: AsyncSession, username: str, password: str) -> Optional[User]:
        """Authenticate user by username/email and password"""
        # Try to get user by username first
        user = await self.get_by_username(db, username)
        
        # If not found, try by email
        if not user:
            user = await self.get_by_email(db, username)
        
        # Verify password
        if user and verify_password(password, user.hashed_password):
            return user
        
        return None
    
    async def update_user(self, db: AsyncSession, user: User, user_data: Dict[str, Any]) -> User:
        """Update user with cache invalidation"""
        # Handle password update
        if "password" in user_data:
            user_data["hashed_password"] = get_password_hash(user_data.pop("password"))
        
        # Store old values for cache invalidation
        old_username = user.username
        old_email = user.email
        
        # Update user
        updated_user = await self.update(db, user, user_data)
        
        # Invalidate old cache keys if username or email changed
        if "username" in user_data and user_data["username"] != old_username:
            await self._delete_cache(self._get_cache_key(f"username:{old_username}"))
        
        if "email" in user_data and user_data["email"] != old_email:
            await self._delete_cache(self._get_cache_key(f"email:{old_email}"))
        
        return updated_user
    
    async def update_role(self, db: AsyncSession, user_id: int, role: str) -> Optional[User]:
        """Update user role"""
        user = await self.get_by_id(db, user_id)
        if user:
            return await self.update_user(db, user, {"role": role})
        return None
    
    async def deactivate_user(self, db: AsyncSession, user_id: int) -> Optional[User]:
        """Deactivate user account"""
        user = await self.get_by_id(db, user_id)
        if user:
            return await self.update_user(db, user, {"is_active": False})
        return None


# Global instance
user_dao = UserDAO()