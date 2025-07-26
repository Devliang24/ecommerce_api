from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from app.schemas.user import User
from app.schemas.product import Product


class OrderItemBase(BaseModel):
    product_id: int
    quantity: int
    price_at_purchase: float


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemInDB(OrderItemBase):
    id: int
    order_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class OrderItem(OrderItemInDB):
    # 简化版本，不包含复杂关系
    pass


class OrderBase(BaseModel):
    shipping_address: str


class OrderCreate(OrderBase):
    pass


class OrderUpdate(BaseModel):
    status: Optional[str] = None


class OrderInDB(OrderBase):
    id: int
    owner_id: int
    total_price: float
    status: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Order(OrderInDB):
    # 简化版本，移除复杂关系避免序列化问题
    pass


class OrderList(BaseModel):
    items: List[Order]
    total: int
    page: int
    per_page: int
    pages: int


class CheckoutRequest(BaseModel):
    shipping_address: str