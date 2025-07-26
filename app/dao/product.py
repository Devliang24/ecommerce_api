from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_, desc, asc, func
from sqlalchemy.orm import selectinload
from app.dao.base import BaseDAO
from app.models.product import Product
from app.models.category import Category
from app.core.config import settings


class ProductDAO(BaseDAO[Product]):
    def __init__(self):
        super().__init__(
            model_class=Product,
            cache_prefix="product",
            cache_ttl=settings.CACHE_TTL_PRODUCT
        )
    
    async def _apply_filters(self, query, **filters):
        """Apply advanced filters to product query"""
        # Category filter
        if "category_id" in filters and filters["category_id"]:
            query = query.where(Product.category_id == filters["category_id"])
        
        # Price range filters
        if "min_price" in filters and filters["min_price"] is not None:
            query = query.where(Product.price >= filters["min_price"])
        
        if "max_price" in filters and filters["max_price"] is not None:
            query = query.where(Product.price <= filters["max_price"])
        
        # Stock filter
        if "in_stock" in filters and filters["in_stock"] is not None:
            if filters["in_stock"]:
                query = query.where(Product.stock > 0)
            else:
                query = query.where(Product.stock <= 0)
        
        # Active products only (default)
        if "include_inactive" not in filters or not filters["include_inactive"]:
            query = query.where(Product.is_active == True)
        
        # Search filter
        if "search" in filters and filters["search"]:
            search_term = f"%{filters['search']}%"
            query = query.where(
                or_(
                    Product.name.ilike(search_term),
                    Product.description.ilike(search_term)
                )
            )
        
        # Sorting
        sort_by = filters.get("sort_by", "created_at")
        sort_order = filters.get("sort_order", "desc")
        
        if hasattr(Product, sort_by):
            sort_column = getattr(Product, sort_by)
            if sort_order.lower() == "asc":
                query = query.order_by(asc(sort_column))
            else:
                query = query.order_by(desc(sort_column))
        
        return query
    
    async def get_with_category(self, db: AsyncSession, product_id: int) -> Optional[Product]:
        """Get product with category relationship"""
        cache_key = self._get_cache_key(f"{product_id}:with_category")
        
        # Try cache first
        cached_product = await self._get_from_cache(cache_key)
        if cached_product:
            return cached_product
        
        # Fallback to database
        result = await db.execute(
            select(Product)
            .options(selectinload(Product.category))
            .where(Product.id == product_id)
        )
        product = result.scalar_one_or_none()
        
        # Cache the result
        if product:
            await self._set_cache(cache_key, product)
        
        return product
    
    async def get_products_with_filters(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        category_id: Optional[int] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None,
        search: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        use_cache: bool = True
    ) -> List[Product]:
        """Get products with advanced filtering"""
        filters = {
            "skip": skip,
            "limit": limit,
            "category_id": category_id,
            "min_price": min_price,
            "max_price": max_price,
            "in_stock": in_stock,
            "search": search,
            "sort_by": sort_by,
            "sort_order": sort_order
        }
        
        # Remove None values for consistent cache key
        filters = {k: v for k, v in filters.items() if v is not None}
        
        cache_key = self._get_list_cache_key(filters)
        
        # Try cache first
        if use_cache:
            cached_products = await self._get_from_cache(cache_key)
            if cached_products:
                return cached_products
        
        # Build query with category relationship
        query = select(Product).options(selectinload(Product.category))
        
        # Apply filters
        query = await self._apply_filters(query, **filters)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        products = result.scalars().all()
        
        # Cache the result
        if use_cache:
            await self._set_cache(cache_key, products)
        
        return products
    
    async def get_by_category(
        self, 
        db: AsyncSession, 
        category_id: int, 
        skip: int = 0, 
        limit: int = 20
    ) -> List[Product]:
        """Get products by category"""
        return await self.get_products_with_filters(
            db, skip=skip, limit=limit, category_id=category_id
        )
    
    async def search_products(
        self, 
        db: AsyncSession, 
        search_term: str, 
        skip: int = 0, 
        limit: int = 20
    ) -> List[Product]:
        """Search products by name or description"""
        return await self.get_products_with_filters(
            db, skip=skip, limit=limit, search=search_term
        )
    
    async def get_products_in_stock(
        self, 
        db: AsyncSession, 
        skip: int = 0, 
        limit: int = 20
    ) -> List[Product]:
        """Get products that are in stock"""
        return await self.get_products_with_filters(
            db, skip=skip, limit=limit, in_stock=True
        )
    
    async def create_product(self, db: AsyncSession, product_data: Dict[str, Any]) -> Product:
        """Create new product"""
        product = await self.create(db, product_data)
        
        # Invalidate category-specific caches
        if "category_id" in product_data:
            await self._delete_cache_pattern(f"{self.cache_prefix}:list:*category_id*{product_data['category_id']}*")
        
        return product
    
    async def update_product(self, db: AsyncSession, product: Product, product_data: Dict[str, Any]) -> Product:
        """Update product with cache invalidation"""
        old_category_id = product.category_id
        
        # Update product
        updated_product = await self.update(db, product, product_data)
        
        # Invalidate category-specific caches if category changed
        if "category_id" in product_data and product_data["category_id"] != old_category_id:
            await self._delete_cache_pattern(f"{self.cache_prefix}:list:*category_id*{old_category_id}*")
            await self._delete_cache_pattern(f"{self.cache_prefix}:list:*category_id*{product_data['category_id']}*")
        
        # Invalidate product with category cache
        await self._delete_cache(self._get_cache_key(f"{updated_product.id}:with_category"))
        
        return updated_product
    
    async def update_stock(self, db: AsyncSession, product_id: int, new_stock: int) -> Optional[Product]:
        """Update product stock"""
        product = await self.get_by_id(db, product_id)
        if product:
            return await self.update_product(db, product, {"stock": new_stock})
        return None
    
    async def decrease_stock(self, db: AsyncSession, product_id: int, quantity: int) -> Optional[Product]:
        """Decrease product stock (for orders)"""
        product = await self.get_by_id(db, product_id)
        if product and product.stock >= quantity:
            new_stock = product.stock - quantity
            return await self.update_stock(db, product_id, new_stock)
        return None
    
    async def get_low_stock_products(self, db: AsyncSession, threshold: int = 10) -> List[Product]:
        """Get products with low stock"""
        result = await db.execute(
            select(Product)
            .where(and_(Product.stock <= threshold, Product.is_active == True))
            .order_by(Product.stock)
        )
        return result.scalars().all()
    
    async def count_products_with_filters(
        self,
        db: AsyncSession,
        category_id: Optional[int] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        in_stock: Optional[bool] = None,
        search: Optional[str] = None
    ) -> int:
        """Count products with filters"""
        query = select(func.count(Product.id))
        
        # Apply filters
        query = await self._apply_filters(
            query,
            category_id=category_id,
            min_price=min_price,
            max_price=max_price,
            in_stock=in_stock,
            search=search
        )
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    async def count_by_category(self, db: AsyncSession, category_id: int) -> int:
        """Count products in a category"""
        return await self.count_products_with_filters(db, category_id=category_id)
    
    async def count_search_results(self, db: AsyncSession, search_term: str) -> int:
        """Count search results"""
        return await self.count_products_with_filters(db, search=search_term)


product_dao = ProductDAO()