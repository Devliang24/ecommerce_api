from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"


class ProductSearchRequest(BaseModel):
    """Request schema for product search endpoint"""
    search: Optional[str] = Field(None, description="Search term for product name and description", max_length=500)
    category_id: Optional[int] = Field(None, description="Filter by category ID", ge=1)
    min_price: Optional[float] = Field(None, description="Minimum price filter", ge=0)
    max_price: Optional[float] = Field(None, description="Maximum price filter", ge=0)
    in_stock: Optional[bool] = Field(None, description="Filter by stock availability")
    sort_by: Optional[str] = Field("created_at", description="Field to sort by")
    sort_order: Optional[SortOrder] = Field(SortOrder.desc, description="Sort order")
    skip: int = Field(0, description="Number of results to skip", ge=0)
    limit: int = Field(20, description="Number of results to return", ge=1, le=100)


class ProductQuickSearchRequest(BaseModel):
    """Request schema for quick product search endpoint"""
    q: str = Field(..., description="Search keyword", max_length=500, min_length=1)
    skip: int = Field(0, description="Number of results to skip", ge=0)
    limit: int = Field(20, description="Number of results to return", ge=1, le=100)