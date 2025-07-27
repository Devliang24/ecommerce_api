from abc import ABC, abstractmethod
from typing import Optional, List, Any, Dict, TypeVar, Generic
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from app.core.config import settings

# Conditional import of redis client
if settings.USE_MOCK_DB:
    from app.mock.redis_client import mock_redis_client as redis_client
else:
    from app.core.redis_client import redis_client
from app.core.config import settings
import hashlib
import json

T = TypeVar('T')


class BaseDAO(Generic[T], ABC):
    def __init__(self, model_class: type, cache_prefix: str, cache_ttl: int = 3600):
        self.model_class = model_class
        self.cache_prefix = cache_prefix
        self.cache_ttl = cache_ttl
    
    def _get_cache_key(self, identifier: str) -> str:
        """Generate cache key with prefix"""
        return f"{self.cache_prefix}:{identifier}"
    
    def _get_list_cache_key(self, params: Dict[str, Any]) -> str:
        """Generate cache key for list queries"""
        # Sort params for consistent key generation
        sorted_params = json.dumps(params, sort_keys=True)
        params_hash = hashlib.md5(sorted_params.encode()).hexdigest()
        return f"{self.cache_prefix}:list:{params_hash}"
    
    async def _get_from_cache(self, key: str) -> Optional[Any]:
        """Get data from cache"""
        try:
            return await redis_client.get(key)
        except Exception:
            return None
    
    async def _set_cache(self, key: str, data: Any, ttl: Optional[int] = None) -> bool:
        """Set data in cache"""
        try:
            cache_ttl = ttl or self.cache_ttl
            return await redis_client.set(key, data, cache_ttl)
        except Exception:
            return False
    
    async def _delete_cache(self, key: str) -> bool:
        """Delete cache key"""
        try:
            return await redis_client.delete(key)
        except Exception:
            return False
    
    async def _delete_cache_pattern(self, pattern: str) -> int:
        """Delete cache keys matching pattern"""
        try:
            return await redis_client.delete_pattern(pattern)
        except Exception:
            return 0
    
    async def _invalidate_cache(self, entity_id: Optional[int] = None):
        """Invalidate cache for entity and related lists"""
        patterns_to_delete = [f"{self.cache_prefix}:list:*"]
        
        if entity_id:
            patterns_to_delete.append(f"{self.cache_prefix}:{entity_id}")
        
        for pattern in patterns_to_delete:
            await self._delete_cache_pattern(pattern)
    
    async def get_by_id(self, db: AsyncSession, entity_id: int, use_cache: bool = True) -> Optional[T]:
        """Get entity by ID with cache-aside pattern"""
        cache_key = self._get_cache_key(str(entity_id))
        
        # Try cache first
        if use_cache:
            cached_data = await self._get_from_cache(cache_key)
            if cached_data is not None:
                return cached_data
        
        # Fallback to database
        result = await db.execute(
            select(self.model_class).where(self.model_class.id == entity_id)
        )
        entity = result.scalar_one_or_none()
        
        # Cache the result
        if entity and use_cache:
            await self._set_cache(cache_key, entity)
        
        return entity
    
    async def get_multi(
        self, 
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 100,
        use_cache: bool = True,
        **filters
    ) -> List[T]:
        """Get multiple entities with optional caching"""
        params = {"skip": skip, "limit": limit, **filters}
        cache_key = self._get_list_cache_key(params)
        
        # Try cache first
        if use_cache:
            cached_data = await self._get_from_cache(cache_key)
            if cached_data is not None:
                return cached_data
        
        # Build query
        query = select(self.model_class)
        
        # Apply filters (to be implemented by subclasses)
        query = await self._apply_filters(query, **filters)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        entities = result.scalars().all()
        
        # Cache the result
        if use_cache:
            await self._set_cache(cache_key, entities)
        
        return entities
    
    async def count(self, db: AsyncSession, **filters) -> int:
        """Count entities with filters"""
        query = select(func.count(self.model_class.id))
        query = await self._apply_filters(query, **filters)
        result = await db.execute(query)
        return result.scalar()
    
    async def create(self, db: AsyncSession, obj_in: dict) -> T:
        """Create new entity and invalidate cache"""
        entity = self.model_class(**obj_in)
        db.add(entity)
        await db.commit()
        await db.refresh(entity)
        
        # Invalidate cache
        await self._invalidate_cache()
        
        return entity
    
    async def update(self, db: AsyncSession, db_obj: T, obj_in: dict) -> T:
        """Update entity and invalidate cache"""
        for field, value in obj_in.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)
        
        await db.commit()
        await db.refresh(db_obj)
        
        # Invalidate cache
        await self._invalidate_cache(db_obj.id)
        
        return db_obj
    
    async def delete(self, db: AsyncSession, entity_id: int) -> bool:
        """Delete entity and invalidate cache"""
        result = await db.execute(
            select(self.model_class).where(self.model_class.id == entity_id)
        )
        entity = result.scalar_one_or_none()
        
        if entity:
            await db.delete(entity)
            await db.commit()
            
            # Invalidate cache
            await self._invalidate_cache(entity_id)
            
            return True
        return False
    
    @abstractmethod
    async def _apply_filters(self, query, **filters):
        """Apply filters to query - to be implemented by subclasses"""
        pass