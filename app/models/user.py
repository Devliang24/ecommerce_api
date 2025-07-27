from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    """用户模型 - 轻量化版本"""
    id: int
    username: str
    email: str
    hashed_password: str
    role: str = "user"  # user, admin
    full_name: Optional[str] = None
    shipping_address: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None