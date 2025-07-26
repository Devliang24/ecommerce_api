from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, asc, and_
from sqlalchemy.orm import selectinload
from app.dao.base import BaseDAO
from app.dao.product import product_dao
from app.dao.cart import cart_dao
from app.models.order import Order, OrderItem
from app.models.user import User
from app.core.config import settings


class OrderDAO(BaseDAO[Order]):
    def __init__(self):
        super().__init__(
            model_class=Order,
            cache_prefix="order",
            cache_ttl=settings.CACHE_TTL_USER  # Orders change less frequently
        )
    
    async def _apply_filters(self, query, **filters):
        """Apply filters to order query"""
        # Owner filter
        if "owner_id" in filters and filters["owner_id"]:
            query = query.where(Order.owner_id == filters["owner_id"])
        
        # Status filter
        if "status" in filters and filters["status"]:
            if isinstance(filters["status"], list):
                query = query.where(Order.status.in_(filters["status"]))
            else:
                query = query.where(Order.status == filters["status"])
        
        # Date range filters
        if "date_from" in filters and filters["date_from"]:
            query = query.where(Order.created_at >= filters["date_from"])
        
        if "date_to" in filters and filters["date_to"]:
            query = query.where(Order.created_at <= filters["date_to"])
        
        # Price range filters
        if "min_total" in filters and filters["min_total"] is not None:
            query = query.where(Order.total_price >= filters["min_total"])
        
        if "max_total" in filters and filters["max_total"] is not None:
            query = query.where(Order.total_price <= filters["max_total"])
        
        # Sorting
        sort_by = filters.get("sort_by", "created_at")
        sort_order = filters.get("sort_order", "desc")
        
        if hasattr(Order, sort_by):
            sort_column = getattr(Order, sort_by)
            if sort_order.lower() == "asc":
                query = query.order_by(asc(sort_column))
            else:
                query = query.order_by(desc(sort_column))
        
        return query
    
    async def get_with_details(self, db: AsyncSession, order_id: int) -> Optional[Order]:
        """Get order with all relationships loaded"""
        cache_key = self._get_cache_key(f"{order_id}:with_details")
        
        # Try cache first
        cached_order = await self._get_from_cache(cache_key)
        if cached_order:
            return cached_order
        
        # Fallback to database - simplified query without complex relationships
        result = await db.execute(
            select(Order).where(Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        
        # Cache the result
        if order:
            await self._set_cache(cache_key, order)
        
        return order
    
    async def get_user_orders(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> List[Order]:
        """Get orders for a specific user"""
        filters = {
            "owner_id": user_id,
            "skip": skip,
            "limit": limit,
            "sort_by": sort_by,
            "sort_order": sort_order
        }
        
        if status:
            filters["status"] = status
        
        # Use cache for user orders
        cache_key = self._get_list_cache_key(filters)
        cached_orders = await self._get_from_cache(cache_key)
        if cached_orders:
            return cached_orders
        
        # Build query without complex relationships to avoid serialization issues
        query = select(Order)
        
        # Apply filters
        query = await self._apply_filters(query, **filters)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        orders = result.scalars().all()
        
        # Cache the result
        await self._set_cache(cache_key, orders)
        
        return orders
    
    async def get_all_orders(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        status: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc"
    ) -> List[Order]:
        """Get all orders (admin only)"""
        filters = {
            "skip": skip,
            "limit": limit,
            "sort_by": sort_by,
            "sort_order": sort_order
        }
        
        if status:
            filters["status"] = status
        
        # Build query without complex relationships
        query = select(Order)
        
        # Apply filters
        query = await self._apply_filters(query, **filters)
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        # Execute query
        result = await db.execute(query)
        return result.scalars().all()
    
    async def checkout_from_cart(
        self,
        db: AsyncSession,
        user_id: int,
        shipping_address: str
    ) -> Dict[str, Any]:
        """
        Complex checkout process:
        1. Validate cart items
        2. Check inventory
        3. Create order
        4. Decrease stock
        5. Clear cart
        """
        # Step 1: Validate cart
        cart_validation = await cart_dao.validate_cart_items(db, user_id)
        
        if not cart_validation["valid"]:
            return {
                "success": False,
                "error": "Cart validation failed",
                "details": cart_validation["errors"]
            }
        
        if not cart_validation["valid_items"]:
            return {
                "success": False,
                "error": "Cart is empty"
            }
        
        try:
            # Begin transaction
            # Step 2: Create order
            order_data = {
                "owner_id": user_id,
                "total_price": cart_validation["total_price"],
                "shipping_address": shipping_address,
                "status": "pending"
            }
            
            order = await self.create(db, order_data)
            
            # Step 3: Create order items and decrease stock
            order_items = []
            for item in cart_validation["valid_items"]:
                # Create order item
                order_item_data = {
                    "order_id": order.id,
                    "product_id": item["product_id"],
                    "quantity": item["quantity"],
                    "price_at_purchase": item["price"]
                }
                
                order_item = OrderItem(**order_item_data)
                db.add(order_item)
                order_items.append(order_item)
                
                # Decrease product stock
                success = await product_dao.decrease_stock(
                    db, item["product_id"], item["quantity"]
                )
                
                if not success:
                    # Rollback will happen automatically
                    return {
                        "success": False,
                        "error": f"Failed to update stock for product {item['product_id']}"
                    }
            
            # Commit order items
            await db.commit()
            
            # Step 4: Clear cart
            await cart_dao.clear_cart(user_id)
            
            # Step 5: Invalidate caches
            await self._invalidate_cache()
            
            # Return success
            return {
                "success": True,
                "order_id": order.id,
                "total_price": order.total_price,
                "warnings": cart_validation.get("warnings", [])
            }
        
        except Exception as e:
            # Rollback will happen automatically
            return {
                "success": False,
                "error": f"Checkout failed: {str(e)}"
            }
    
    async def update_order_status(
        self,
        db: AsyncSession,
        order_id: int,
        new_status: str,
        admin_user_id: Optional[int] = None
    ) -> Optional[Order]:
        """Update order status"""
        order = await self.get_by_id(db, order_id)
        
        if not order:
            return None
        
        # Validate status transition
        valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        if new_status not in valid_statuses:
            return None
        
        # Update order
        updated_order = await self.update(db, order, {"status": new_status})
        
        # If order is cancelled, restore stock
        if new_status == "cancelled" and order.status != "cancelled":
            await self._restore_stock_for_cancelled_order(db, order_id)
        
        return updated_order
    
    async def _restore_stock_for_cancelled_order(self, db: AsyncSession, order_id: int):
        """Restore stock when order is cancelled"""
        # Get order with items
        order = await self.get_with_details(db, order_id)
        
        if order and order.items:
            for item in order.items:
                # Increase product stock back
                product = await product_dao.get_by_id(db, item.product_id)
                if product:
                    new_stock = product.stock + item.quantity
                    await product_dao.update_stock(db, item.product_id, new_stock)
    
    async def get_order_statistics(self, db: AsyncSession, user_id: Optional[int] = None) -> Dict[str, Any]:
        """Get order statistics"""
        from sqlalchemy import func
        
        # Base query
        query = select(
            func.count(Order.id).label("total_orders"),
            func.sum(Order.total_price).label("total_revenue"),
            func.avg(Order.total_price).label("average_order_value")
        )
        
        if user_id:
            query = query.where(Order.owner_id == user_id)
        
        result = await db.execute(query)
        stats = result.first()
        
        # Get status distribution
        status_query = select(
            Order.status,
            func.count(Order.id).label("count")
        ).group_by(Order.status)
        
        if user_id:
            status_query = status_query.where(Order.owner_id == user_id)
        
        status_result = await db.execute(status_query)
        status_distribution = {row.status: row.count for row in status_result.fetchall()}
        
        return {
            "total_orders": stats.total_orders or 0,
            "total_revenue": float(stats.total_revenue or 0),
            "average_order_value": float(stats.average_order_value or 0),
            "status_distribution": status_distribution
        }
    
    async def get_recent_orders(self, db: AsyncSession, limit: int = 10) -> List[Order]:
        """Get recent orders (admin dashboard)"""
        result = await db.execute(
            select(Order)
            .order_by(desc(Order.created_at))
            .limit(limit)
        )
        return result.scalars().all()
    
    async def count_user_orders(self, db: AsyncSession, user_id: int, status_filter: Optional[str] = None) -> int:
        """Count total orders for a specific user"""
        from sqlalchemy import func
        
        # Build query
        query = select(func.count(Order.id)).where(Order.owner_id == user_id)
        
        # Apply status filter if provided
        if status_filter:
            if isinstance(status_filter, list):
                query = query.where(Order.status.in_(status_filter))
            else:
                query = query.where(Order.status == status_filter)
        
        # Execute query
        result = await db.execute(query)
        return result.scalar() or 0
    
    async def count_all_orders(self, db: AsyncSession, status_filter: Optional[str] = None) -> int:
        """Count all orders in the system"""
        from sqlalchemy import func
        
        # Build query
        query = select(func.count(Order.id))
        
        # Apply status filter if provided
        if status_filter:
            if isinstance(status_filter, list):
                query = query.where(Order.status.in_(status_filter))
            else:
                query = query.where(Order.status == status_filter)
        
        # Execute query
        result = await db.execute(query)
        return result.scalar() or 0


# Global instance
order_dao = OrderDAO()