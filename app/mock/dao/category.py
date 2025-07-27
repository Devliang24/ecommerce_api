"""Mock Category DAO for lightweight deployment"""
from typing import Optional, List
from datetime import datetime
from app.models.category import Category
from app.mock.database import mock_db


class MockCategoryDAO:
    """Mock implementation of Category DAO"""
    
    async def get_by_id(self, category_id: int) -> Optional[Category]:
        """Get category by ID"""
        category_data = mock_db.categories.get(category_id)
        if category_data:
            return Category(**category_data)
        return None
    
    async def get_by_name(self, name: str) -> Optional[Category]:
        """Get category by name"""
        for category_data in mock_db.categories.values():
            if category_data["name"] == name:
                return Category(**category_data)
        return None
    
    async def create_category(self, category_data: dict) -> Category:
        """Create new category"""
        category_id = mock_db.get_next_category_id()
        
        new_category = {
            "id": category_id,
            "name": category_data["name"],
            "description": category_data.get("description", ""),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Store in mock database
        mock_db.categories[category_id] = new_category
        
        return Category(**new_category)
    
    async def update_category(self, category: Category, update_data: dict) -> Category:
        """Update category"""
        if category.id in mock_db.categories:
            # Update fields
            for key, value in update_data.items():
                mock_db.categories[category.id][key] = value
            
            mock_db.categories[category.id]["updated_at"] = datetime.utcnow()
            
            return Category(**mock_db.categories[category.id])
        return category
    
    async def delete_category(self, category_id: int) -> bool:
        """Delete category"""
        if category_id in mock_db.categories:
            # Check if any products use this category
            for product in mock_db.products.values():
                if product.get("category_id") == category_id:
                    # Don't delete if products exist
                    return False
            
            del mock_db.categories[category_id]
            return True
        return False
    
    async def get_categories(self, skip: int = 0, limit: int = 20) -> List[Category]:
        """Get list of categories"""
        categories = list(mock_db.categories.values())
        # Sort by name
        categories.sort(key=lambda x: x["name"])
        
        # Apply pagination
        paginated = categories[skip:skip + limit]
        
        return [Category(**cat_data) for cat_data in paginated]
    
    async def count_categories(self) -> int:
        """Count total categories"""
        return len(mock_db.categories)
    
    async def get_category_product_count(self, category_id: int) -> int:
        """Get count of products in category"""
        count = 0
        for product in mock_db.products.values():
            if product.get("category_id") == category_id:
                count += 1
        return count
    
    async def get_all_categories(self) -> List[Category]:
        """Get all categories (alias for compatibility)"""
        return await self.get_categories()


# Global mock category DAO instance
mock_category_dao = MockCategoryDAO()