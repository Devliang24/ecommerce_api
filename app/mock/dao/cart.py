"""Mock Cart DAO for lightweight deployment"""
from typing import Optional, Dict, Any
from datetime import datetime
from app.mock.database import mock_db


class MockCartDAO:
    """Mock implementation of Cart DAO"""
    
    async def get_cart(self, user_id: int) -> Dict[str, Any]:
        """Get user's cart"""
        cart = mock_db.carts.get(user_id, {})
        
        # Build cart response
        items = []
        total = 0.0
        
        for product_id, quantity in cart.items():
            if product_id == "updated_at":
                continue
                
            product_data = mock_db.products.get(int(product_id))
            if product_data:
                item_total = product_data["price"] * quantity
                items.append({
                    "product_id": int(product_id),
                    "product_name": product_data["name"],
                    "product_price": product_data["price"],
                    "quantity": quantity,
                    "subtotal": item_total
                })
                total += item_total
        
        return {
            "owner_id": user_id,
            "items": items,
            "total_price": total,
            "total_items": len(items),
            "updated_at": cart.get("updated_at", datetime.utcnow())
        }
    
    async def add_item(self, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        """Add item to cart"""
        # Initialize cart if not exists
        if user_id not in mock_db.carts:
            mock_db.carts[user_id] = {}
        
        # Check product exists and has stock
        product = mock_db.products.get(product_id)
        if not product:
            raise ValueError("Product not found")
        
        if product["stock"] < quantity:
            raise ValueError("Insufficient stock")
        
        # Add or update quantity
        current_qty = mock_db.carts[user_id].get(str(product_id), 0)
        new_qty = current_qty + quantity
        
        if product["stock"] < new_qty:
            raise ValueError("Insufficient stock")
        
        mock_db.carts[user_id][str(product_id)] = new_qty
        mock_db.carts[user_id]["updated_at"] = datetime.utcnow()
        
        return await self.get_cart(user_id)
    
    async def update_item(self, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        """Update item quantity in cart"""
        if user_id not in mock_db.carts:
            mock_db.carts[user_id] = {}
        
        # Check product exists and has stock
        product = mock_db.products.get(product_id)
        if not product:
            raise ValueError("Product not found")
        
        if quantity <= 0:
            # Remove item if quantity is 0 or negative
            return await self.remove_item(user_id, product_id)
        
        if product["stock"] < quantity:
            raise ValueError("Insufficient stock")
        
        mock_db.carts[user_id][str(product_id)] = quantity
        mock_db.carts[user_id]["updated_at"] = datetime.utcnow()
        
        return await self.get_cart(user_id)
    
    async def remove_item(self, user_id: int, product_id: int) -> Dict[str, Any]:
        """Remove item from cart"""
        if user_id in mock_db.carts and str(product_id) in mock_db.carts[user_id]:
            del mock_db.carts[user_id][str(product_id)]
            mock_db.carts[user_id]["updated_at"] = datetime.utcnow()
        
        return await self.get_cart(user_id)
    
    async def clear_cart(self, user_id: int) -> bool:
        """Clear user's cart"""
        if user_id in mock_db.carts:
            mock_db.carts[user_id] = {"updated_at": datetime.utcnow()}
        return True
    
    async def get_cart_items_for_checkout(self, user_id: int) -> list:
        """Get cart items for checkout"""
        cart = mock_db.carts.get(user_id, {})
        items = []
        
        for product_id, quantity in cart.items():
            if product_id == "updated_at":
                continue
                
            product_data = mock_db.products.get(int(product_id))
            if product_data:
                items.append({
                    "product_id": int(product_id),
                    "product": product_data,
                    "quantity": quantity,
                    "price": product_data["price"]
                })
        
        return items
    
    async def get_item_quantity(self, user_id: int, product_id: int) -> int:
        """Get item quantity in cart"""
        cart = mock_db.carts.get(user_id, {})
        return cart.get(str(product_id), 0)
    
    async def update_item_quantity(self, user_id: int, product_id: int, quantity: int) -> bool:
        """Update item quantity in cart"""
        try:
            await self.update_item(user_id, product_id, quantity)
            return True
        except Exception:
            return False


# Global mock cart DAO instance
mock_cart_dao = MockCartDAO()