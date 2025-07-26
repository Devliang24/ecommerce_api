from pydantic import BaseModel
from typing import Optional, List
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


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    stock: Optional[int] = None
    category_id: Optional[int] = None
    is_active: Optional[bool] = None


class ProductInDB(ProductBase):
    id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Product(ProductInDB):
    category: Optional[Category] = None


class ProductList(BaseModel):
    items: List[Product]
    total: int
    page: int
    per_page: int
    pages: int


class ProductFilter(BaseModel):
    skip: int = 0
    limit: int = 20
    sort_by: Optional[str] = "created_at"
    sort_order: Optional[str] = "desc"
    category_id: Optional[int] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    in_stock: Optional[bool] = None
    search: Optional[str] = None