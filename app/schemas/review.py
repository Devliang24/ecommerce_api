from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.schemas.user import User


class ReviewBase(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str] = None


class ReviewCreate(ReviewBase):
    pass


class ReviewUpdate(BaseModel):
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating from 1 to 5")
    comment: Optional[str] = None


class ReviewInDB(ReviewBase):
    id: int
    product_id: int
    author_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class Review(ReviewInDB):
    author: Optional[User] = None


class ReviewList(BaseModel):
    items: List[Review]
    total: int
    page: int
    per_page: int
    pages: int