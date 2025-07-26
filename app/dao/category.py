from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.dao.base import BaseDAO
from app.models.category import Category
from app.core.config import settings


class CategoryDAO(BaseDAO[Category]):
    def __init__(self):
        super().__init__(
            model_class=Category,
            cache_prefix="category",
            cache_ttl=settings.CACHE_TTL_CATEGORY
        )
    
    async def _apply_filters(self, query, **filters):
        """Apply filters to category query"""
        if "search" in filters and filters["search"]:
            search_term = f"%{filters['search']}%"
            query = query.where(
                Category.name.ilike(search_term)
            )
        
        return query
    
    async def get_by_name(self, db: AsyncSession, name: str) -> Optional[Category]:
        """Get category by name with caching"""
        cache_key = self._get_cache_key(f"name:{name}")
        
        # Try cache first
        cached_category = await self._get_from_cache(cache_key)
        if cached_category:
            return cached_category
        
        # Fallback to database
        result = await db.execute(
            select(Category).where(Category.name == name)
        )
        category = result.scalar_one_or_none()
        
        # Cache the result
        if category:
            await self._set_cache(cache_key, category)
        
        return category
    
    async def get_all_categories(self, db: AsyncSession, use_cache: bool = True) -> list[Category]:
        """Get all categories (typically used for dropdowns)"""
        cache_key = self._get_cache_key("all")
        
        # Try cache first
        if use_cache:
            cached_categories = await self._get_from_cache(cache_key)
            if cached_categories:
                return cached_categories
        
        # Fallback to database
        result = await db.execute(
            select(Category).order_by(Category.name)
        )
        categories = result.scalars().all()
        
        # Cache the result
        if use_cache:
            await self._set_cache(cache_key, categories)
        
        return categories
    
    async def create_category(self, db: AsyncSession, category_data: Dict[str, Any]) -> Category:
        """Create new category"""
        category = await self.create(db, category_data)
        
        # Invalidate name-based cache
        await self._delete_cache(self._get_cache_key(f"name:{category.name}"))
        await self._delete_cache(self._get_cache_key("all"))
        
        return category
    
    async def update_category(self, db: AsyncSession, category: Category, category_data: Dict[str, Any]) -> Category:
        """Update category with cache invalidation"""
        old_name = category.name
        
        # Update category
        updated_category = await self.update(db, category, category_data)
        
        # Invalidate old name cache if name changed
        if "name" in category_data and category_data["name"] != old_name:
            await self._delete_cache(self._get_cache_key(f"name:{old_name}"))
        
        # Invalidate all categories cache
        await self._delete_cache(self._get_cache_key("all"))
        
        return updated_category
    
    async def delete_category(self, db: AsyncSession, category_id: int) -> bool:
        """Delete category and invalidate caches"""
        # Get category first to get the name for cache invalidation
        category = await self.get_by_id(db, category_id, use_cache=False)
        
        if category:
            success = await self.delete(db, category_id)
            if success:
                # Invalidate name-based cache
                await self._delete_cache(self._get_cache_key(f"name:{category.name}"))
                await self._delete_cache(self._get_cache_key("all"))
            return success
        
        return False


# Global instance
category_dao = CategoryDAO()