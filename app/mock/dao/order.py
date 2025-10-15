"""Mock Order DAO for lightweight deployment"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.order import Order, OrderItem
from app.models.user import User
from app.mock.database import mock_db


class MockOrderDAO:
    """Mock implementation of Order DAO"""
    
    async def get_by_id(self, order_id: int) -> Optional[Order]:
        """Get order by ID"""
        order_data = mock_db.orders.get(order_id)
        if order_data:
            order = Order(**order_data)

            # Attach order items
            order.items = []
            for item_data in mock_db.order_items:
                if item_data["order_id"] == order_id:
                    item = OrderItem(**item_data)
                    # Attach product info
                    product = mock_db.products.get(item_data["product_id"])
                    if product:
                        item.product = type('Product', (), product)()
                    order.items.append(item)

            # Attach user info
            user_data = mock_db.users.get(order_data["owner_id"])
            if user_data:
                order.user = User(**user_data)

            return order
        return None
    
    async def get_with_details(self, order_id: int) -> Optional[Order]:
        """Get order by ID with full details.
        
        For the mock DAO, `get_by_id` already returns the order with
        attached items, product info for each item, and user info. This
        method is provided to satisfy callers expecting a more explicit
        name.
        """
        return await self.get_by_id(order_id)
    
    async def create_order(self, user_id: int, order_data: dict) -> Order:
        """Create new order"""
        order_id = mock_db.get_next_order_id()

        new_order = {
            "id": order_id,
            "owner_id": user_id,
            "total_price": order_data["total_price"],
            "status": order_data.get("status", "pending"),
            "shipping_address": order_data.get("shipping_address", ""),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }

        # Store order
        mock_db.orders[order_id] = new_order

        # Create order items
        items = []
        for item_data in order_data.get("items", []):
            item_id = mock_db.get_next_order_item_id()
            new_item = {
                "id": item_id,
                "order_id": order_id,
                "product_id": item_data["product_id"],
                "quantity": item_data["quantity"],
                "price_at_purchase": item_data["price_at_purchase"],
                "created_at": datetime.utcnow()
            }
            mock_db.order_items.append(new_item)

            # Create OrderItem object with product
            item = OrderItem(**new_item)
            product = mock_db.products.get(item_data["product_id"])
            if product:
                item.product = type('Product', (), product)()
            items.append(item)

        # Create Order object
        order = Order(**new_order)
        order.items = items

        # Attach user info
        user_data = mock_db.users.get(user_id)
        if user_data:
            order.user = User(**user_data)

        return order
    
    async def update_order(self, order: Order, update_data: dict) -> Order:
        """Update order"""
        if order.id in mock_db.orders:
            # Update fields
            for key, value in update_data.items():
                mock_db.orders[order.id][key] = value
            
            mock_db.orders[order.id]["updated_at"] = datetime.utcnow()
            
            # Return updated order
            return await self.get_by_id(order.id)
        return order
    
    async def get_user_orders(self, user_id: int, skip: int = 0, limit: int = 20, **filters) -> List[Order]:
        """Get user's orders"""
        user_orders = []

        for order_data in mock_db.orders.values():
            if order_data["owner_id"] == user_id:
                # Apply status filter if provided
                if filters.get("status") and order_data["status"] != filters["status"]:
                    continue
                user_orders.append(order_data)

        # Sorting
        sort_by = (filters.get("sort_by") or "created_at").lower()
        sort_order = (filters.get("sort_order") or "desc").lower()
        reverse = sort_order == "desc"

        def sort_key(x):
            if sort_by == "total_price":
                return x.get("total_price", 0)
            if sort_by == "status":
                return x.get("status", "")
            # default created_at
            return x.get("created_at")

        user_orders.sort(key=sort_key, reverse=reverse)

        # Apply pagination
        paginated = user_orders[skip:skip + limit]

        # Convert to Order objects with items
        result = []
        for order_data in paginated:
            order = Order(**order_data)

            # Attach order items
            order.items = []
            for item_data in mock_db.order_items:
                if item_data["order_id"] == order_data["id"]:
                    item = OrderItem(**item_data)
                    # Attach product info
                    product = mock_db.products.get(item_data["product_id"])
                    if product:
                        item.product = type('Product', (), product)()
                    order.items.append(item)

            result.append(order)

        return result

    async def count_user_orders(self, user_id: int, **filters) -> int:
        """Count user's orders"""
        count = 0
        for order_data in mock_db.orders.values():
            if order_data["owner_id"] == user_id:
                # Apply status filter if provided
                if filters.get("status") and order_data["status"] != filters["status"]:
                    continue
                count += 1
        return count
    
    async def get_all_orders(self, skip: int = 0, limit: int = 20, **filters) -> List[Order]:
        """Get all orders (admin)"""
        all_orders = list(mock_db.orders.values())

        # Apply filters
        if filters.get("status"):
            all_orders = [o for o in all_orders if o["status"] == filters["status"]]

        # Sorting
        sort_by = (filters.get("sort_by") or "created_at").lower()
        sort_order = (filters.get("sort_order") or "desc").lower()
        reverse = sort_order == "desc"

        def sort_key(x):
            if sort_by == "total_price":
                return x.get("total_price", 0)
            if sort_by == "status":
                return x.get("status", "")
            # default created_at
            return x.get("created_at")

        all_orders.sort(key=sort_key, reverse=reverse)

        # Apply pagination
        paginated = all_orders[skip:skip + limit]

        # Convert to Order objects with items and user
        result = []
        for order_data in paginated:
            order = Order(**order_data)

            # Attach order items
            order.items = []
            for item_data in mock_db.order_items:
                if item_data["order_id"] == order_data["id"]:
                    item = OrderItem(**item_data)
                    # Attach product info
                    product = mock_db.products.get(item_data["product_id"])
                    if product:
                        item.product = type('Product', (), product)()
                    order.items.append(item)

            # Attach user info
            user_data = mock_db.users.get(order_data["owner_id"])
            if user_data:
                order.user = User(**user_data)

            result.append(order)

        return result

    async def count_all_orders(self, **filters) -> int:
        """Count all orders"""
        all_orders = list(mock_db.orders.values())

        # Apply filters
        if filters.get("status"):
            all_orders = [o for o in all_orders if o["status"] == filters["status"]]

        return len(all_orders)
    
    async def get_order_stats(self) -> dict:
        """Get order statistics"""
        total_orders = len(mock_db.orders)
        total_revenue = sum(o["total_price"] for o in mock_db.orders.values())

        status_counts = {}
        for order in mock_db.orders.values():
            status = order["status"]
            status_counts[status] = status_counts.get(status, 0) + 1

        return {
            "total_orders": total_orders,
            "total_revenue": total_revenue,
            "average_order_value": total_revenue / total_orders if total_orders > 0 else 0,
            "status_breakdown": status_counts
        }

    async def checkout_from_cart(self, user_id: int, shipping_address: str) -> dict:
        """Create order from cart items"""
        from app.mock.dao.cart import mock_cart_dao
        from app.mock.dao.product import mock_product_dao

        # Get cart items
        cart_items = await mock_cart_dao.get_cart_items_for_checkout(user_id)

        if not cart_items:
            return {
                "success": False,
                "error": "购物车为空"
            }

        # Validate stock and build order items
        order_items = []
        total_price = 0.0
        warnings = []

        for cart_item in cart_items:
            product = await mock_product_dao.get_by_id(cart_item["product_id"])
            if not product:
                return {
                    "success": False,
                    "error": f"产品 ID {cart_item['product_id']} 不存在"
                }

            if not product.is_active:
                return {
                    "success": False,
                    "error": f"产品 {product.name} 已下架"
                }

            if product.stock < cart_item["quantity"]:
                return {
                    "success": False,
                    "error": f"产品 {product.name} 库存不足"
                }

            # Build order item
            order_items.append({
                "product_id": cart_item["product_id"],
                "quantity": cart_item["quantity"],
                "price_at_purchase": product.price
            })
            total_price += product.price * cart_item["quantity"]

        # Create order
        order_data = {
            "total_price": total_price,
            "shipping_address": shipping_address,
            "status": "pending",
            "items": order_items
        }

        order = await self.create_order(user_id, order_data)

        # Update product stock
        for item in order_items:
            product = await mock_product_dao.get_by_id(item["product_id"])
            if product:
                mock_db.products[item["product_id"]]["stock"] -= item["quantity"]

        # Clear cart
        await mock_cart_dao.clear_cart(user_id)

        return {
            "success": True,
            "order_id": order.id,
            "total_price": total_price,
            "warnings": warnings
        }


# Global mock order DAO instance
mock_order_dao = MockOrderDAO()
