from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Order:
    """订单模型 - 轻量化版本"""
    id: int
    owner_id: int
    total_price: float
    status: str = "pending"  # pending, confirmed, shipped, delivered, cancelled
    shipping_address: str = ""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class OrderItem:
    """订单项模型 - 轻量化版本"""
    id: int
    order_id: int
    product_id: int
    quantity: int
    price_at_purchase: float
    created_at: Optional[datetime] = None