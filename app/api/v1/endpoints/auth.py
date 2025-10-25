from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBasicCredentials, HTTPBasic
from app.core.deps_loader import get_user_repository
from app.repositories.user import UserRepository
from app.schemas.user import UserCreate, User, UserLogin
from app.core.utils import make_response, user_to_dict
from app.api.deps import get_current_user

router = APIRouter()


@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    user_repo: UserRepository = Depends(get_user_repository),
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
    existing_user = await user_repo.get_by_username(user_data.username)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # Check if email already exists
    existing_email = await user_repo.get_by_email(user_data.email)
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
    user = await user_repo.create_user(user_dict)
    
    return make_response(
        success=True,
        code=201,
        message="用户注册成功",
        data=user_to_dict(user)
    )


@router.post("/login")
async def login(
    login_data: UserLogin,
    user_repo: UserRepository = Depends(get_user_repository)
) -> Dict[str, Any]:
    """
    用户登录接口

    使用用户名和密码进行登录，返回JWT访问令牌。

    - **username**: 用户名
    - **password**: 密码

    Returns JWT access token if login successful.
    """
    # Get user by username
    user = await user_repo.get_by_username(login_data.username)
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

    # Create JWT token
    from app.core.security import create_user_token
    from app.core.config import settings
    access_token = create_user_token(user.id, user.username, user.role)

    return make_response(
        success=True,
        code=200,
        message="登录成功",
        data={
            "access_token": access_token,
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": user_to_dict(user)
        }
    )




@router.delete("/session")
async def logout() -> Dict[str, Any]:
    """
    用户登出接口

    JWT Token无需服务端状态，客户端直接清除保存的token即可。
    如果需要实现token黑名单，可以将token加入Redis黑名单。
    """
    return make_response(
        success=True,
        code=200,
        message="登出成功",
        data={
            "instruction": "客户端请清除保存的JWT Token"
        }
    )


# JWT Token认证说明
# 本系统使用JWT Token进行认证
# 1. 调用 /login 接口获取 access_token
# 2. 后续请求在请求头中包含: Authorization: Bearer {access_token}
# 预置账户: admin/admin123, demo/demo123
