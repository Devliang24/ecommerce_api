from typing import List, Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dao.user import user_dao
from app.api.deps import get_current_user, get_current_admin_user
from app.schemas.user import User, UserUpdate, UserUpdateRole
from app.models.user import User as UserModel
from app.core.utils import make_response, user_to_dict, make_paginated_response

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
    db: AsyncSession = Depends(get_db)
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
        existing_user = await user_dao.get_by_username(db, update_data["username"])
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已存在"
            )
    
    # Check if email is being updated and is unique
    if "email" in update_data:
        existing_user = await user_dao.get_by_email(db, update_data["email"])
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )
    
    # Update user
    updated_user = await user_dao.update_user(db, current_user, update_data)
    
    return make_response(
        success=True,
        code=200,
        message="用户信息更新成功",
        data=user_to_dict(updated_user)
    )


@router.get("/")
async def get_all_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of users to return"),
    search: str = Query(None, description="Search users by username, email, or full name"),
    role: str = Query(None, description="Filter by role"),
    is_active: bool = Query(None, description="Filter by active status"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    current_admin: UserModel = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get all users with filtering and pagination.
    
    Accessible by: Admin only
    
    Query parameters:
    - **skip**: Number of users to skip (pagination)
    - **limit**: Number of users to return (max 100)
    - **search**: Search in username, email, or full name
    - **role**: Filter by user role
    - **is_active**: Filter by active status
    - **sort_by**: Field to sort by (created_at, username, email, etc.)
    - **sort_order**: Sort order (asc or desc)
    """
    # Build filters
    filters = {
        "search": search,
        "role": role,
        "is_active": is_active,
        "sort_by": sort_by,
        "sort_order": sort_order
    }
    
    # Remove None values
    filters = {k: v for k, v in filters.items() if v is not None}
    
    # Get users and count
    users = await user_dao.get_multi(
        db, 
        skip=skip, 
        limit=limit,
        **filters
    )
    
    # Get total count for pagination
    total_count = await user_dao.count(db, **{k: v for k, v in filters.items() if k not in ['sort_by', 'sort_order']})
    
    # Convert users to dict format
    users_data = [user_to_dict(user) for user in users]
    
    # Calculate page number
    page = (skip // limit) + 1
    
    return make_paginated_response(
        items=users_data,
        total=total_count,
        page=page,
        page_size=limit,
        message="获取用户列表成功"
    )


@router.put("/{user_id}/role", response_model=User)
async def update_user_role(
    user_id: int,
    role_update: UserUpdateRole,
    current_admin: UserModel = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a user's role.
    
    Accessible by: Admin only
    
    - **role**: new role (user or admin)
    """
    # Validate role
    if role_update.role not in ["user", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role. Must be 'user' or 'admin'"
        )
    
    # Get target user
    target_user = await user_dao.get_by_id(db, user_id)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent admin from demoting themselves
    if target_user.id == current_admin.id and role_update.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own admin role"
        )
    
    # Update role
    updated_user = await user_dao.update_role(db, user_id, role_update.role)
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return updated_user


@router.patch("/{user_id}/deactivate", response_model=User)
async def deactivate_user(
    user_id: int,
    current_admin: UserModel = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Deactivate a user account.
    
    Accessible by: Admin only
    """
    # Get target user
    target_user = await user_dao.get_by_id(db, user_id)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Prevent admin from deactivating themselves
    if target_user.id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate your own account"
        )
    
    # Deactivate user
    updated_user = await user_dao.deactivate_user(db, user_id)
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return updated_user


@router.patch("/{user_id}/activate", response_model=User)
async def activate_user(
    user_id: int,
    current_admin: UserModel = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Activate a user account.
    
    Accessible by: Admin only
    """
    # Get target user
    target_user = await user_dao.get_by_id(db, user_id)
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Activate user
    updated_user = await user_dao.update_user(db, target_user, {"is_active": True})
    return updated_user


@router.get("/{user_id}", response_model=User)
async def get_user_by_id(
    user_id: int,
    current_admin: UserModel = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get user by ID.
    
    Accessible by: Admin only
    """
    user = await user_dao.get_by_id(db, user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user