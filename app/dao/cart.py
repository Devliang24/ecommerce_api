from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.redis_client import redis_client
from app.dao.product import product_dao
from app.schemas.cart import Cart, CartItem


class CartDAO:
    def __init__(self):
        self.cache_prefix = "cart"
    
    def _get_cart_key(self, user_id: int) -> str:
        """Generate cart key for user"""
        return f"{self.cache_prefix}:{user_id}"
    
    async def get_cart(self, db: AsyncSession, user_id: int) -> Cart:
        """Get user's cart with product details"""
        cart_key = self._get_cart_key(user_id)
        
        # Get cart data from Redis
        cart_data = await redis_client.hgetall(cart_key)
        
        cart_items = []
        total_price = 0.0
        total_items = 0
        
        # Process each item in cart
        for product_id_str, quantity in cart_data.items():
            try:
                product_id = int(product_id_str)
                quantity = int(quantity) if isinstance(quantity, str) else quantity
                
                # Get product details
                product = await product_dao.get_with_category(db, product_id)
                
                if product and product.is_active:
                    subtotal = product.price * quantity
                    
                    cart_item = CartItem(
                        product_id=product_id,
                        quantity=quantity,
                        product=product,
                        subtotal=subtotal
                    )
                    
                    cart_items.append(cart_item)
                    total_price += subtotal
                    total_items += quantity
                else:
                    # Remove invalid/inactive products from cart
                    await self.remove_item(user_id, product_id)
            
            except (ValueError, TypeError):
                # Invalid data, skip
                continue
        
        return Cart(
            owner_id=user_id,
            items=cart_items,
            total_price=round(total_price, 2),
            total_items=total_items
        )
    
    async def add_item(self, user_id: int, product_id: int, quantity: int) -> bool:
        """Add item to cart or update quantity"""
        cart_key = self._get_cart_key(user_id)
        
        # Get current quantity
        current_quantity = await redis_client.hget(cart_key, str(product_id))
        
        if current_quantity:
            # Update existing item
            new_quantity = int(current_quantity) + quantity
        else:
            # Add new item
            new_quantity = quantity
        
        # Ensure quantity is positive
        if new_quantity <= 0:
            return await self.remove_item(user_id, product_id)
        
        # Set the new quantity
        return await redis_client.hset(cart_key, str(product_id), new_quantity)
    
    async def update_item_quantity(self, user_id: int, product_id: int, quantity: int) -> bool:
        """Update item quantity in cart"""
        if quantity <= 0:
            return await self.remove_item(user_id, product_id)
        
        cart_key = self._get_cart_key(user_id)
        return await redis_client.hset(cart_key, str(product_id), quantity)
    
    async def remove_item(self, user_id: int, product_id: int) -> bool:
        """Remove item from cart"""
        cart_key = self._get_cart_key(user_id)
        return await redis_client.hdel(cart_key, str(product_id))
    
    async def clear_cart(self, user_id: int) -> bool:
        """Clear entire cart"""
        cart_key = self._get_cart_key(user_id)
        return await redis_client.delete(cart_key)
    
    async def get_item_quantity(self, user_id: int, product_id: int) -> int:
        """Get quantity of specific item in cart"""
        cart_key = self._get_cart_key(user_id)
        quantity = await redis_client.hget(cart_key, str(product_id))
        return int(quantity) if quantity else 0
    
    async def get_cart_item_count(self, user_id: int) -> int:
        """Get total number of items in cart"""
        cart_key = self._get_cart_key(user_id)
        cart_data = await redis_client.hgetall(cart_key)
        
        total_items = 0
        for quantity in cart_data.values():
            try:
                total_items += int(quantity) if isinstance(quantity, str) else quantity
            except (ValueError, TypeError):
                continue
        
        return total_items
    
    async def validate_cart_items(self, db: AsyncSession, user_id: int) -> Dict[str, Any]:
        """Validate cart items for checkout"""
        cart = await self.get_cart(db, user_id)
        
        validation_result = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "total_price": 0.0,
            "valid_items": []
        }
        
        for item in cart.items:
            # Check if product exists and is active
            product = await product_dao.get_by_id(db, item.product_id)
            
            if not product:
                validation_result["valid"] = False
                validation_result["errors"].append(f"Product {item.product_id} not found")
                continue
            
            if not product.is_active:
                validation_result["valid"] = False
                validation_result["errors"].append(f"Product '{product.name}' is no longer available")
                continue
            
            # Check stock availability
            if product.stock < item.quantity:
                if product.stock == 0:
                    validation_result["valid"] = False
                    validation_result["errors"].append(f"Product '{product.name}' is out of stock")
                else:
                    validation_result["valid"] = False
                    validation_result["errors"].append(
                        f"Product '{product.name}' has only {product.stock} items available, but {item.quantity} requested"
                    )
                continue
            
            # Check for price changes
            if abs(product.price - item.product.price) > 0.01:
                validation_result["warnings"].append(
                    f"Price for '{product.name}' has changed from ${item.product.price:.2f} to ${product.price:.2f}"
                )
            
            # Add valid item
            validation_result["valid_items"].append({
                "product_id": item.product_id,
                "quantity": item.quantity,
                "price": product.price,
                "subtotal": product.price * item.quantity
            })
            validation_result["total_price"] += product.price * item.quantity
        
        validation_result["total_price"] = round(validation_result["total_price"], 2)
        
        return validation_result
    
    async def merge_carts(self, source_user_id: int, target_user_id: int) -> bool:
        """Merge one cart into another (useful for login scenarios)"""
        source_cart_key = self._get_cart_key(source_user_id)
        target_cart_key = self._get_cart_key(target_user_id)
        
        # Get source cart data
        source_cart_data = await redis_client.hgetall(source_cart_key)
        
        if not source_cart_data:
            return True
        
        # Get target cart data
        target_cart_data = await redis_client.hgetall(target_cart_key)
        
        # Merge carts
        for product_id, quantity in source_cart_data.items():
            try:
                quantity = int(quantity) if isinstance(quantity, str) else quantity
                
                if product_id in target_cart_data:
                    # Add to existing quantity
                    existing_quantity = int(target_cart_data[product_id]) if isinstance(target_cart_data[product_id], str) else target_cart_data[product_id]
                    new_quantity = existing_quantity + quantity
                else:
                    # Add new item
                    new_quantity = quantity
                
                await redis_client.hset(target_cart_key, product_id, new_quantity)
            
            except (ValueError, TypeError):
                continue
        
        # Clear source cart
        await redis_client.delete(source_cart_key)
        
        return True


# Global instance
cart_dao = CartDAO()