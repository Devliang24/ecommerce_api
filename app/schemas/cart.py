from pydantic import BaseModel
from typing import List, Optional
from app.schemas.product import Product


class CartItemBase(BaseModel):
    product_id: int
    quantity: int


class CartItemCreate(CartItemBase):
    pass


class CartItemUpdate(BaseModel):
    quantity: int


class CartItem(CartItemBase):
    product: Optional[Product] = None
    subtotal: float


class Cart(BaseModel):
    owner_id: int
    items: List[CartItem] = []
    total_price: float = 0.0
    total_items: int = 0