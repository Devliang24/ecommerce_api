from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps_loader import get_user_repository
from app.repositories.user import UserRepository
from app.api.deps import get_current_user
from app.schemas.user import UserUpdate
from app.models.user import User as UserModel
from app.core.utils import make_response, user_to_dict

router = APIRouter()


@router.get("/me")
async def get_current_user_info(
    current_user: UserModel = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get current user information.
    
    Accessible by: User, Admin
    """
    return make_response(
        success=True,
        code=200,
        message="获取用户信息成功",
        data=user_to_dict(current_user)
    )


@router.put("/me")
async def update_current_user(
    user_update: UserUpdate,
    current_user: UserModel = Depends(get_current_user),
    user_repo: UserRepository = Depends(get_user_repository),
) -> Dict[str, Any]:
    """
    Update current user information.
    
    Accessible by: User, Admin
    
    - **username**: new username (must be unique)
    - **email**: new email (must be unique)
    - **full_name**: new full name
    - **shipping_address**: new shipping address
    """
    # Convert to dict and remove None values
    update_data = user_update.model_dump(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="没有可更新的字段"
        )
    
    # Check if username is being updated and is unique
    if "username" in update_data:
        existing_user = await user_repo.get_by_username(update_data["username"])
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
    
    # Check if email is being updated and is unique
    if "email" in update_data:
        existing_user = await user_repo.get_by_email(update_data["email"])
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )
    
    # Update user
    updated_user = await user_repo.update_user(current_user, update_data)
    
    return make_response(
        success=True,
        code=200,
        message="用户信息更新成功",
        data=user_to_dict(updated_user)
    )

