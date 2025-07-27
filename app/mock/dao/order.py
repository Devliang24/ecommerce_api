"""Mock Order DAO for lightweight deployment"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.order import Order, OrderItem
from app.models.user import User
from app.mock.database import mock_db


class MockOrderDAO:
    """Mock implementation of Order DAO"""
    
    async def get_by_id(self, db, order_id: int) -> Optional[Order]:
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
            user_data = mock_db.users.get(order_data["user_id"])
            if user_data:
                order.user = User(**user_data)
            
            return order
        return None
    
    async def create_order(self, db, user_id: int, order_data: dict) -> Order:
        """Create new order"""
        order_id = mock_db.get_next_order_id()
        
        new_order = {
            "id": order_id,
            "user_id": user_id,
            "total_amount": order_data["total_amount"],
            "status": order_data.get("status", "pending"),
            "shipping_address": order_data.get("shipping_address", ""),
            "payment_method": order_data.get("payment_method", ""),
            "payment_status": order_data.get("payment_status", "pending"),
            "notes": order_data.get("notes", ""),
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
                "unit_price": item_data["unit_price"],
                "subtotal": item_data["quantity"] * item_data["unit_price"],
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
    
    async def update_order(self, db, order: Order, update_data: dict) -> Order:
        """Update order"""
        if order.id in mock_db.orders:
            # Update fields
            for key, value in update_data.items():
                mock_db.orders[order.id][key] = value
            
            mock_db.orders[order.id]["updated_at"] = datetime.utcnow()
            
            # Return updated order
            return await self.get_by_id(db, order.id)
        return order
    
    async def get_user_orders(self, db, user_id: int, skip: int = 0, limit: int = 20, **filters) -> List[Order]:
        """Get user's orders"""
        user_orders = []
        
        for order_data in mock_db.orders.values():
            if order_data["user_id"] == user_id:
                # Apply status filter if provided
                if filters.get("status") and order_data["status"] != filters["status"]:
                    continue
                user_orders.append(order_data)
        
        # Sort by created_at desc
        user_orders.sort(key=lambda x: x["created_at"], reverse=True)
        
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
    
    async def count_user_orders(self, db, user_id: int, **filters) -> int:
        """Count user's orders"""
        count = 0
        for order_data in mock_db.orders.values():
            if order_data["user_id"] == user_id:
                # Apply status filter if provided
                if filters.get("status") and order_data["status"] != filters["status"]:
                    continue
                count += 1
        return count
    
    async def get_all_orders(self, db, skip: int = 0, limit: int = 20, **filters) -> List[Order]:
        """Get all orders (admin)"""
        all_orders = list(mock_db.orders.values())
        
        # Apply filters
        if filters.get("status"):
            all_orders = [o for o in all_orders if o["status"] == filters["status"]]
        
        if filters.get("payment_status"):
            all_orders = [o for o in all_orders if o["payment_status"] == filters["payment_status"]]
        
        # Sort by created_at desc
        all_orders.sort(key=lambda x: x["created_at"], reverse=True)
        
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
            user_data = mock_db.users.get(order_data["user_id"])
            if user_data:
                order.user = User(**user_data)
            
            result.append(order)
        
        return result
    
    async def count_all_orders(self, db, **filters) -> int:
        """Count all orders"""
        all_orders = list(mock_db.orders.values())
        
        # Apply filters
        if filters.get("status"):
            all_orders = [o for o in all_orders if o["status"] == filters["status"]]
        
        if filters.get("payment_status"):
            all_orders = [o for o in all_orders if o["payment_status"] == filters["payment_status"]]
        
        return len(all_orders)
    
    async def get_order_stats(self, db) -> dict:
        """Get order statistics"""
        total_orders = len(mock_db.orders)
        total_revenue = sum(o["total_amount"] for o in mock_db.orders.values())
        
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


# Global mock order DAO instance
mock_order_dao = MockOrderDAO()