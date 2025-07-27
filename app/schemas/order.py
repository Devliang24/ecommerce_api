from pydantic import BaseModel
from datetime import datetime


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


class CheckoutRequest(BaseModel):
    shipping_address: str