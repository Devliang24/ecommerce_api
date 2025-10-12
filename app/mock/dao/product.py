"""Mock Product DAO for lightweight deployment"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.product import Product
from app.models.category import Category
from app.mock.database import mock_db


class MockProductDAO:
    """Mock implementation of Product DAO"""
    
    async def get_by_id(self, product_id: int) -> Optional[Product]:
        """Get product by ID"""
        product_data = mock_db.products.get(product_id)
        if product_data:
            product = Product(**product_data)
            # Attach category if exists
            if product_data.get("category_id"):
                category_data = mock_db.categories.get(product_data["category_id"])
                if category_data:
                    product.category = Category(**category_data)
            return product
        return None
    
    async def create_product(self, product_data: dict) -> Product:
        """Create new product"""
        product_id = mock_db.get_next_product_id()
        
        new_product = {
            "id": product_id,
            "name": product_data["name"],
            "description": product_data.get("description", ""),
            "price": product_data["price"],
            "stock": product_data.get("stock", 0),
            "category_id": product_data.get("category_id"),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Store in mock database
        mock_db.products[product_id] = new_product
        
        product = Product(**new_product)
        # Attach category if exists
        if new_product.get("category_id"):
            category_data = mock_db.categories.get(new_product["category_id"])
            if category_data:
                product.category = Category(**category_data)
        
        return product
    
    async def update_product(self, product: Product, update_data: dict) -> Product:
        """Update product"""
        if product.id in mock_db.products:
            # Update fields
            for key, value in update_data.items():
                mock_db.products[product.id][key] = value
            
            mock_db.products[product.id]["updated_at"] = datetime.utcnow()
            
            updated_product = Product(**mock_db.products[product.id])
            # Attach category if exists
            if mock_db.products[product.id].get("category_id"):
                category_data = mock_db.categories.get(mock_db.products[product.id]["category_id"])
                if category_data:
                    updated_product.category = Category(**category_data)
            
            return updated_product
        return product
    
    async def delete_product(self, product_id: int) -> bool:
        """Delete product"""
        if product_id in mock_db.products:
            del mock_db.products[product_id]
            return True
        return False
    
    async def get_products(self, skip: int = 0, limit: int = 20, **filters) -> List[Product]:
        """Get list of products with filters"""
        products = list(mock_db.products.values())
        
        # Apply filters
        if filters.get("category_id"):
            products = [p for p in products if p["category_id"] == filters["category_id"]]
        
        if filters.get("min_price") is not None:
            products = [p for p in products if p["price"] >= filters["min_price"]]
        
        if filters.get("max_price") is not None:
            products = [p for p in products if p["price"] <= filters["max_price"]]
        
        if filters.get("in_stock_only"):
            products = [p for p in products if p["stock"] > 0]
        
        # Add search filter
        if filters.get("search"):
            search_term = filters["search"].lower()
            products = [p for p in products if 
                       search_term in p["name"].lower() or 
                       search_term in p.get("description", "").lower()]
        
        # Sort
        sort_by = filters.get("sort_by", "created_at")
        reverse = filters.get("sort_order", "desc") == "desc"
        
        if sort_by in ["price", "stock", "created_at"]:
            products.sort(key=lambda x: x[sort_by], reverse=reverse)
        
        # Apply pagination
        paginated = products[skip:skip + limit]
        
        # Convert to Product objects with categories
        result = []
        for product_data in paginated:
            product = Product(**product_data)
            if product_data.get("category_id"):
                category_data = mock_db.categories.get(product_data["category_id"])
                if category_data:
                    product.category = Category(**category_data)
            result.append(product)
        
        return result
    
    async def count_products(self, **filters) -> int:
        """Count products with filters"""
        products = list(mock_db.products.values())
        
        # Apply same filters as get_products
        if filters.get("category_id"):
            products = [p for p in products if p["category_id"] == filters["category_id"]]
        
        if filters.get("min_price") is not None:
            products = [p for p in products if p["price"] >= filters["min_price"]]
        
        if filters.get("max_price") is not None:
            products = [p for p in products if p["price"] <= filters["max_price"]]
        
        if filters.get("in_stock_only"):
            products = [p for p in products if p["stock"] > 0]
        
        # Add search filter
        if filters.get("search"):
            search_term = filters["search"].lower()
            products = [p for p in products if 
                       search_term in p["name"].lower() or 
                       search_term in p.get("description", "").lower()]
        
        return len(products)
    
    async def search_products(self, keyword: str, skip: int = 0, limit: int = 20) -> List[Product]:
        """Search products by keyword"""
        keyword_lower = keyword.lower()
        
        matching_products = []
        for product_data in mock_db.products.values():
            # Search in name and description
            if (keyword_lower in product_data["name"].lower() or 
                keyword_lower in product_data.get("description", "").lower()):
                matching_products.append(product_data)
        
        # Sort by created_at desc
        matching_products.sort(key=lambda x: x["created_at"], reverse=True)
        
        # Apply pagination
        paginated = matching_products[skip:skip + limit]
        
        # Convert to Product objects with categories
        result = []
        for product_data in paginated:
            product = Product(**product_data)
            if product_data.get("category_id"):
                category_data = mock_db.categories.get(product_data["category_id"])
                if category_data:
                    product.category = Category(**category_data)
            result.append(product)
        
        return result
    
    async def count_search_results(self, keyword: str) -> int:
        """Count search results"""
        keyword_lower = keyword.lower()
        
        count = 0
        for product_data in mock_db.products.values():
            if (keyword_lower in product_data["name"].lower() or 
                keyword_lower in product_data.get("description", "").lower()):
                count += 1
        
        return count
    
    async def update_stock(self, product_id: int, quantity_delta: int) -> bool:
        """Update product stock"""
        if product_id in mock_db.products:
            mock_db.products[product_id]["stock"] += quantity_delta
            mock_db.products[product_id]["updated_at"] = datetime.utcnow()
            return True
        return False


# Global mock product DAO instance
mock_product_dao = MockProductDAO()