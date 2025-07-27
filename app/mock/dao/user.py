"""Mock User DAO for lightweight deployment"""
from typing import Optional, List
from datetime import datetime
from app.models.user import User
from app.mock.database import mock_db
from app.core.security import get_password_hash


class MockUserDAO:
    """Mock implementation of User DAO"""
    
    async def get_by_id(self, db, user_id: int) -> Optional[User]:
        """Get user by ID"""
        user_data = mock_db.users.get(user_id)
        if user_data:
            return User(**user_data)
        return None
    
    async def get_by_username(self, db, username: str) -> Optional[User]:
        """Get user by username"""
        for user_data in mock_db.users.values():
            if user_data["username"] == username:
                return User(**user_data)
        return None
    
    async def get_by_email(self, db, email: str) -> Optional[User]:
        """Get user by email"""
        for user_data in mock_db.users.values():
            if user_data["email"] == email:
                return User(**user_data)
        return None
    
    async def create_user(self, db, user_data: dict) -> User:
        """Create new user"""
        user_id = mock_db.get_next_user_id()
        
        # Hash password if provided
        if "password" in user_data:
            user_data["hashed_password"] = get_password_hash(user_data.pop("password"))
        
        # Create user data
        new_user = {
            "id": user_id,
            "username": user_data["username"],
            "email": user_data["email"],
            "hashed_password": user_data.get("hashed_password", ""),
            "role": user_data.get("role", "user"),
            "is_active": user_data.get("is_active", True),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        # Store in mock database
        mock_db.users[user_id] = new_user
        
        return User(**new_user)
    
    async def update_user(self, db, user: User, update_data: dict) -> User:
        """Update user"""
        if user.id in mock_db.users:
            # Update fields
            for key, value in update_data.items():
                if key == "password":
                    mock_db.users[user.id]["hashed_password"] = get_password_hash(value)
                else:
                    mock_db.users[user.id][key] = value
            
            mock_db.users[user.id]["updated_at"] = datetime.utcnow()
            
            return User(**mock_db.users[user.id])
        return user
    
    async def delete_user(self, db, user_id: int) -> bool:
        """Delete user"""
        if user_id in mock_db.users:
            del mock_db.users[user_id]
            return True
        return False
    
    async def get_users(self, db, skip: int = 0, limit: int = 20) -> List[User]:
        """Get list of users"""
        users = list(mock_db.users.values())
        # Sort by created_at desc
        users.sort(key=lambda x: x["created_at"], reverse=True)
        
        # Apply pagination
        paginated = users[skip:skip + limit]
        
        return [User(**user_data) for user_data in paginated]
    
    async def count_users(self, db) -> int:
        """Count total users"""
        return len(mock_db.users)
    
    async def authenticate_user(self, db, username: str, password: str) -> Optional[User]:
        """Authenticate user"""
        user = await self.get_by_username(db, username)
        if user:
            from app.core.security import verify_password
            if verify_password(password, user.hashed_password):
                return user
        return None


# Global mock user DAO instance
mock_user_dao = MockUserDAO()