from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"


class OrderStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    shipped = "shipped"
    delivered = "delivered"
    cancelled = "cancelled"


class OrderScope(str, Enum):
    user = "user"
    all = "all"


class OrderSearchRequest(BaseModel):
    """Request schema for order search endpoint"""
    status: Optional[OrderStatus] = Field(None, description="Filter by order status")
    sort_by: Optional[str] = Field("created_at", description="Field to sort by")
    sort_order: Optional[SortOrder] = Field(SortOrder.desc, description="Sort order")
    skip: int = Field(0, description="Number of results to skip", ge=0)
    limit: int = Field(20, description="Number of results to return", ge=1, le=100)


class AdminOrderSearchRequest(BaseModel):
    """Request schema for admin order search endpoint"""
    status: Optional[OrderStatus] = Field(None, description="Filter by order status")
    user_id: Optional[int] = Field(None, description="Filter by specific user ID", ge=1)
    sort_by: Optional[str] = Field("created_at", description="Field to sort by")
    sort_order: Optional[SortOrder] = Field(SortOrder.desc, description="Sort order")
    skip: int = Field(0, description="Number of results to skip", ge=0)
    limit: int = Field(20, description="Number of results to return", ge=1, le=100)