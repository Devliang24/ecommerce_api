from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dao.user import user_dao
from app.schemas.user import UserCreate, User
from app.core.utils import make_response, user_to_dict

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Register a new user.
    
    - **username**: unique username
    - **email**: unique email address
    - **password**: password (will be hashed)
    - **full_name**: optional full name
    - **shipping_address**: optional shipping address
    
    Returns the created user (without password).
    """
    # Check if username already exists
    existing_user = await user_dao.get_by_username(db, user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # Check if email already exists
    existing_email = await user_dao.get_by_email(db, user_data.email)
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # Create user data
    user_dict = user_data.model_dump()
    
    # Use provided role or default to 'user'
    if "role" not in user_dict or not user_dict["role"]:
        user_dict["role"] = "user"
    
    # Create user
    user = await user_dao.create_user(db, user_dict)
    
    return make_response(
        success=True,
        code=201,
        message="用户注册成功",
        data=user_to_dict(user)
    )


# HTTP Basic Auth doesn't need separate login endpoints
# Authentication is handled automatically by the HTTPBasic dependency