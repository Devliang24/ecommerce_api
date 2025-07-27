from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.schemas.category import Category


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    stock: int
    category_id: int


class ProductCreate(ProductBase):
    pass


class ProductInDB(ProductBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Product(ProductInDB):
    category: Optional[Category] = None