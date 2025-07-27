"""Mock database implementation for lightweight deployment"""
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
from contextlib import asynccontextmanager


class MockDB:
    """In-memory database simulation"""
    
    def __init__(self):
        # Storage for different tables
        self.users: Dict[int, dict] = {}
        self.products: Dict[int, dict] = {}
        self.categories: Dict[int, dict] = {}
        self.orders: Dict[int, dict] = {}
        self.order_items: List[dict] = []
        self.carts: Dict[int, dict] = {}  # user_id -> cart data
        
        # ID counters
        self.user_id_counter = 1
        self.product_id_counter = 1
        self.category_id_counter = 1
        self.order_id_counter = 1
        self.order_item_id_counter = 1
        
        # Initialize with some test data
        self._init_test_data()
    
    def _init_test_data(self):
        """Initialize with test data"""
        # Add test categories
        self.categories[1] = {
            "id": 1,
            "name": "Electronics",
            "description": "Electronic devices and gadgets",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.categories[2] = {
            "id": 2,
            "name": "Books",
            "description": "Books and publications",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.category_id_counter = 3
        
        # Add test products
        self.products[1] = {
            "id": 1,
            "name": "iPhone 15",
            "description": "Latest Apple smartphone",
            "price": 999.99,
            "stock": 50,
            "category_id": 1,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.products[2] = {
            "id": 2,
            "name": "Python Programming",
            "description": "Learn Python programming",
            "price": 49.99,
            "stock": 100,
            "category_id": 2,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.products[3] = {
            "id": 3,
            "name": "MacBook Pro",
            "description": "Professional laptop computer",
            "price": 1999.99,
            "stock": 25,
            "category_id": 1,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.products[4] = {
            "id": 4,
            "name": "JavaScript Guide",
            "description": "Complete JavaScript programming guide",
            "price": 39.99,
            "stock": 75,
            "category_id": 2,
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.product_id_counter = 5
        
        # Add test users
        self.users[1] = {
            "id": 1,
            "username": "admin",
            "email": "admin@example.com",
            "full_name": "System Administrator",
            "shipping_address": "123 Admin Street, Admin City, 12345",
            "hashed_password": "$2b$12$/wstJatRFOv/TzlGZYtk5ewIW.OnwuNNi0aEIAq7dYLdv2Fzncfvu",  # admin123
            "role": "admin",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.users[2] = {
            "id": 2,
            "username": "demo",
            "email": "demo@example.com",
            "full_name": "Demo User",
            "shipping_address": "456 Demo Lane, Demo Town, 67890",
            "hashed_password": "$2b$12$jpeakU35LOyrEBAlVo9cFut68vOvETGy6N/YvakNUgeAFVXzovaoW",  # demo123
            "role": "user",
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        self.user_id_counter = 3
    
    def get_next_user_id(self) -> int:
        """Get next user ID"""
        id = self.user_id_counter
        self.user_id_counter += 1
        return id
    
    def get_next_product_id(self) -> int:
        """Get next product ID"""
        id = self.product_id_counter
        self.product_id_counter += 1
        return id
    
    def get_next_category_id(self) -> int:
        """Get next category ID"""
        id = self.category_id_counter
        self.category_id_counter += 1
        return id
    
    def get_next_order_id(self) -> int:
        """Get next order ID"""
        id = self.order_id_counter
        self.order_id_counter += 1
        return id
    
    def get_next_order_item_id(self) -> int:
        """Get next order item ID"""
        id = self.order_item_id_counter
        self.order_item_id_counter += 1
        return id


# Global mock database instance
mock_db = MockDB()


class MockSession:
    """Mock database session"""
    
    def __init__(self):
        self.db = mock_db
        self._committed = False
        self._rolled_back = False
    
    async def commit(self):
        """Mock commit"""
        self._committed = True
        await asyncio.sleep(0)  # Simulate async operation
    
    async def rollback(self):
        """Mock rollback"""
        self._rolled_back = True
        await asyncio.sleep(0)
    
    async def close(self):
        """Mock close"""
        await asyncio.sleep(0)
    
    async def refresh(self, obj):
        """Mock refresh"""
        await asyncio.sleep(0)
    
    def add(self, obj):
        """Mock add"""
        pass
    
    async def execute(self, query):
        """Mock execute - returns a mock result"""
        return MockResult()
    
    async def scalar(self, query):
        """Mock scalar - returns first result"""
        result = await self.execute(query)
        return result.scalar_one_or_none()


class MockResult:
    """Mock query result"""
    
    def __init__(self, data=None):
        self.data = data or []
    
    def scalar_one_or_none(self):
        """Return first result or None"""
        return self.data[0] if self.data else None
    
    def scalars(self):
        """Return scalars"""
        return MockScalars(self.data)
    
    def all(self):
        """Return all results"""
        return self.data
    
    def first(self):
        """Return first result"""
        return self.data[0] if self.data else None


class MockScalars:
    """Mock scalars result"""
    
    def __init__(self, data):
        self.data = data
    
    def all(self):
        """Return all results"""
        return self.data
    
    def first(self):
        """Return first result"""
        return self.data[0] if self.data else None


@asynccontextmanager
async def get_mock_db():
    """Get mock database session"""
    session = MockSession()
    try:
        yield session
    finally:
        await session.close()