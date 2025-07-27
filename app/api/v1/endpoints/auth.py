from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasicCredentials, HTTPBasic
from app.core.deps_loader import user_dao
from app.schemas.user import UserCreate, User, UserLogin
from app.core.utils import make_response, user_to_dict
from app.api.deps import get_current_user

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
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
    existing_user = await user_dao.get_by_username( user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # Check if email already exists
    existing_email = await user_dao.get_by_email( user_data.email)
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
    user = await user_dao.create_user( user_dict)
    
    return make_response(
        success=True,
        code=201,
        message="用户注册成功",
        data=user_to_dict(user)
    )


@router.post("/login")
async def login(
    login_data: UserLogin
) -> Dict[str, Any]:
    """
    用户登录接口
    
    使用用户名和密码进行登录，返回用户信息。
    注意：本系统使用HTTP Basic Auth，实际认证通过请求头进行。
    
    - **username**: 用户名
    - **password**: 密码
    
    Returns user information if login successful.
    """
    # Get user by username
    user = await user_dao.get_by_username(login_data.username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # Verify password
    from app.core.security import verify_password
    if not verify_password(login_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误"
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账户已被禁用"
        )
    
    return make_response(
        success=True,
        code=200,
        message="登录成功",
        data={
            "user": user_to_dict(user),
            "auth_method": "basic_auth",
            "instruction": "后续请求请使用HTTP Basic Auth，在Authorization头中包含Base64编码的用户名:密码"
        }
    )


@router.get("/me")
async def get_current_user_info(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    获取当前登录用户信息
    
    需要HTTP Basic Auth认证。
    在Authorization头中包含: Basic base64(username:password)
    
    Returns current authenticated user information.
    """
    return make_response(
        success=True,
        code=200,
        message="获取用户信息成功",
        data=user_to_dict(current_user)
    )


@router.post("/logout")
async def logout() -> Dict[str, Any]:
    """
    用户登出接口
    
    HTTP Basic Auth无需服务端状态，客户端直接清除认证信息即可。
    """
    return make_response(
        success=True,
        code=200,
        message="登出成功",
        data={
            "instruction": "客户端请清除保存的认证信息"
        }
    )


# HTTP Basic Auth说明
# 本系统使用HTTP Basic Auth进行认证，每个需要认证的请求都需要在请求头中包含认证信息
# Authorization: Basic base64(username:password)
# 预置账户: admin/admin123, demo/demo123