from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, asc, func
from sqlalchemy.orm import selectinload
from app.dao.base import BaseDAO
from app.models.review import Review
from app.models.user import User
from app.core.config import settings


class ReviewDAO(BaseDAO[Review]):
    def __init__(self):
        super().__init__(
            model_class=Review,
            cache_prefix="review",
            cache_ttl=settings.CACHE_TTL_PRODUCT  # Use same TTL as products
        )
    
    async def get_by_id(self, db: AsyncSession, entity_id: int, use_cache: bool = True) -> Optional[Review]:
        """Get review by ID without loading relationships to avoid serialization issues"""
        cache_key = self._get_cache_key(entity_id)
        
        # Try cache first
        if use_cache:
            cached_entity = await self._get_from_cache(cache_key)
            if cached_entity is not None:
                return cached_entity
        
        # Fallback to database without loading relationships
        result = await db.execute(
            select(self.model_class).where(self.model_class.id == entity_id)
        )
        entity = result.scalar_one_or_none()
        
        # Cache the result
        if entity and use_cache:
            await self._set_cache(cache_key, entity)
        
        return entity
    
    async def _apply_filters(self, query, **filters):
        """Apply filters to review query"""
        # Product filter
        if "product_id" in filters and filters["product_id"]:
            query = query.where(Review.product_id == filters["product_id"])
        
        # Author filter
        if "author_id" in filters and filters["author_id"]:
            query = query.where(Review.author_id == filters["author_id"])
        
        # Rating filter
        if "min_rating" in filters and filters["min_rating"] is not None:
            query = query.where(Review.rating >= filters["min_rating"])
        
        if "max_rating" in filters and filters["max_rating"] is not None:
            query = query.where(Review.rating <= filters["max_rating"])
        
        # Sorting
        sort_by = filters.get("sort_by", "created_at")
        sort_order = filters.get("sort_order", "desc")
        
        if hasattr(Review, sort_by):
            sort_column = getattr(Review, sort_by)
            if sort_order.lower() == "asc":
                query = query.order_by(asc(sort_column))
            else:
                query = query.order_by(desc(sort_column))
        
        return query
    
    async def get_reviews_for_product(
        self,
        db: AsyncSession,
        product_id: int,
        skip: int = 0,
        limit: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        use_cache: bool = True
    ) -> List[Review]:
        """Get reviews for a specific product with pagination"""
        filters = {
            "product_id": product_id,
            "skip": skip,
            "limit": limit,
            "sort_by": sort_by,
            "sort_order": sort_order
        }
        
        cache_key = self._get_list_cache_key(filters)
        
        # Try cache first
        if use_cache:
            cached_reviews = await self._get_from_cache(cache_key)
            if cached_reviews:
                return cached_reviews
        
        # Build query without author relationship to avoid issues
        query = select(Review)
        
        # Apply filters
        query = await self._apply_filters(query, **filters)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        reviews = result.scalars().all()
        
        # Cache the result
        if use_cache:
            await self._set_cache(cache_key, reviews)
        
        return reviews
    
    async def get_reviews_by_user(
        self,
        db: AsyncSession,
        author_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[Review]:
        """Get reviews written by a specific user"""
        filters = {
            "author_id": author_id,
            "skip": skip,
            "limit": limit,
            "sort_by": "created_at",
            "sort_order": "desc"
        }
        
        # Build query without author relationship to avoid serialization issues
        query = select(Review)
        query = await self._apply_filters(query, **filters)
        query = query.offset(skip).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def count_reviews_for_product(self, db: AsyncSession, product_id: int) -> int:
        """Count total reviews for a product"""
        cache_key = self._get_cache_key(f"count:product:{product_id}")
        
        # Try cache first
        cached_count = await self._get_from_cache(cache_key)
        if cached_count is not None:
            return cached_count
        
        # Fallback to database
        result = await db.execute(
            select(func.count(Review.id)).where(Review.product_id == product_id)
        )
        count = result.scalar()
        
        # Cache the result
        await self._set_cache(cache_key, count)
        
        return count
    
    async def get_average_rating_for_product(self, db: AsyncSession, product_id: int) -> Optional[float]:
        """Get average rating for a product"""
        cache_key = self._get_cache_key(f"avg_rating:product:{product_id}")
        
        # Try cache first
        cached_avg = await self._get_from_cache(cache_key)
        if cached_avg is not None:
            return cached_avg
        
        # Fallback to database
        result = await db.execute(
            select(func.avg(Review.rating)).where(Review.product_id == product_id)
        )
        avg_rating = result.scalar()
        
        # Cache the result
        if avg_rating is not None:
            avg_rating = round(float(avg_rating), 2)
            await self._set_cache(cache_key, avg_rating)
        
        return avg_rating
    
    async def get_rating_distribution_for_product(self, db: AsyncSession, product_id: int) -> Dict[int, int]:
        """Get rating distribution (1-5 stars) for a product"""
        cache_key = self._get_cache_key(f"rating_dist:product:{product_id}")
        
        # Try cache first
        cached_dist = await self._get_from_cache(cache_key)
        if cached_dist is not None:
            return cached_dist
        
        # Fallback to database
        result = await db.execute(
            select(Review.rating, func.count(Review.id))
            .where(Review.product_id == product_id)
            .group_by(Review.rating)
        )
        
        # Initialize distribution with zeros
        distribution = {1: 0, 2: 0, 3: 0, 4: 0, 5: 0}
        
        # Fill with actual counts
        for rating, count in result.fetchall():
            distribution[rating] = count
        
        # Cache the result
        await self._set_cache(cache_key, distribution)
        
        return distribution
    
    async def create_review(self, db: AsyncSession, review_data: Dict[str, Any]) -> Review:
        """Create new review"""
        review = await self.create(db, review_data)
        
        # Invalidate product-specific caches
        product_id = review_data["product_id"]
        await self._delete_cache(self._get_cache_key(f"count:product:{product_id}"))
        await self._delete_cache(self._get_cache_key(f"avg_rating:product:{product_id}"))
        await self._delete_cache(self._get_cache_key(f"rating_dist:product:{product_id}"))
        
        # Invalidate product review lists
        await self._delete_cache_pattern(f"{self.cache_prefix}:list:*product_id*{product_id}*")
        
        # Return the review directly without reloading
        return review
    
    async def update_review(self, db: AsyncSession, review: Review, review_data: Dict[str, Any]) -> Review:
        """Update review with cache invalidation"""
        product_id = review.product_id
        
        # Update review
        updated_review = await self.update(db, review, review_data)
        
        # Invalidate product-specific caches if rating changed
        if "rating" in review_data:
            await self._delete_cache(self._get_cache_key(f"avg_rating:product:{product_id}"))
            await self._delete_cache(self._get_cache_key(f"rating_dist:product:{product_id}"))
        
        return updated_review
    
    async def delete_review(self, db: AsyncSession, review_id: int) -> bool:
        """Delete review and invalidate caches"""
        # Get review first to get product_id for cache invalidation
        review = await self.get_by_id(db, review_id, use_cache=False)
        
        if review:
            success = await self.delete(db, review_id)
            if success:
                # Invalidate product-specific caches
                product_id = review.product_id
                await self._delete_cache(self._get_cache_key(f"count:product:{product_id}"))
                await self._delete_cache(self._get_cache_key(f"avg_rating:product:{product_id}"))
                await self._delete_cache(self._get_cache_key(f"rating_dist:product:{product_id}"))
                
                # Invalidate product review lists
                await self._delete_cache_pattern(f"{self.cache_prefix}:list:*product_id*{product_id}*")
            
            return success
        
        return False
    
    async def user_has_reviewed_product(self, db: AsyncSession, user_id: int, product_id: int) -> bool:
        """Check if user has already reviewed a product"""
        result = await db.execute(
            select(Review.id)
            .where(Review.author_id == user_id, Review.product_id == product_id)
        )
        return result.scalar_one_or_none() is not None
    
    async def count_product_reviews(self, db: AsyncSession, product_id: int) -> int:
        """Count total reviews for a specific product"""
        result = await db.execute(
            select(func.count(Review.id)).where(Review.product_id == product_id)
        )
        return result.scalar() or 0
    
    async def count_user_reviews(self, db: AsyncSession, user_id: int) -> int:
        """Count total reviews written by a specific user"""
        result = await db.execute(
            select(func.count(Review.id)).where(Review.author_id == user_id)
        )
        return result.scalar() or 0


# Global instance
review_dao = ReviewDAO()