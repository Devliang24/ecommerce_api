from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Product:
    """商品模型 - 轻量化版本"""
    id: int
    name: str
    description: Optional[str]
    price: float
    stock: int
    category_id: int
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None