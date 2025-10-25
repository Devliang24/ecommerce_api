from datetime import datetime
from dataclasses import is_dataclass, asdict
import uuid
from typing import Any, Dict, Optional


def make_response(
    success: bool = True,
    code: int = 200,
    message: str = "操作成功",
    data: Optional[Any] = None
) -> Dict[str, Any]:
    """
    创建统一响应格式的简单函数 - 确保所有数据都是JSON可序列化的
    """
    return {
        "success": success,
        "code": code,
        "message": message,
        "data": convert_datetime_to_str(data) if data else None,
        "timestamp": datetime.now().isoformat(),  # 直接转换为字符串
        "request_id": str(uuid.uuid4())[:8]
    }


def convert_datetime_to_str(obj: Any) -> Any:
    """
    递归转换datetime对象为ISO格式字符串
    """
    # 处理 dataclass 对象
    if is_dataclass(obj):
        base = asdict(obj)
        # 合并 dataclass 动态属性（如 order.items, product.category 等）
        try:
            extras = {k: v for k, v in getattr(obj, "__dict__", {}).items() if k not in base}
            if extras:
                base.update(extras)
        except Exception:
            pass
        return convert_datetime_to_str(base)
    # 处理 Pydantic BaseModel(v2) 或类似对象
    if hasattr(obj, "model_dump") and callable(getattr(obj, "model_dump")):
        try:
            return convert_datetime_to_str(obj.model_dump())
        except Exception:
            pass
    if isinstance(obj, datetime):
        return obj.isoformat()
    elif isinstance(obj, dict):
        return {k: convert_datetime_to_str(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_datetime_to_str(item) for item in obj]
    elif isinstance(obj, tuple) or isinstance(obj, set):
        return [convert_datetime_to_str(item) for item in list(obj)]
    # 通用对象：使用 __dict__ 进行序列化（用于简单对象，如动态 product 对象）
    elif hasattr(obj, "__dict__"):
        try:
            data = {
                k: v
                for k, v in vars(obj).items()
                if not k.startswith("_sa_")
            }
            return convert_datetime_to_str(data)
        except Exception:
            return str(obj)
    else:
        return obj


def user_to_dict(user) -> Dict[str, Any]:
    """
    将User模型转换为安全的字典格式 - 所有datetime都转换为字符串
    """
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "shipping_address": user.shipping_address,
        "role": user.role,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None
    }


def make_paginated_response(
    items: list,
    total: int,
    page: int,
    page_size: int,
    message: str = "获取数据成功"
) -> Dict[str, Any]:
    """
    创建分页响应 - 确保items中的datetime都被转换
    """
    total_pages = (total + page_size - 1) // page_size
    
    # 确保items中的datetime对象都被转换为字符串
    safe_items = convert_datetime_to_str(items)
    
    paginated_data = {
        "items": safe_items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1
    }
    
    return make_response(
        success=True,
        code=200,
        message=message,
        data=paginated_data
    )
