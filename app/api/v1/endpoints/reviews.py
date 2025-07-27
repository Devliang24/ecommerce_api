from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dao.review import review_dao
from app.dao.product import product_dao
from app.api.deps import get_current_user
from app.schemas.review import Review, ReviewCreate, ReviewUpdate
from app.models.user import User
from app.core.utils import make_response, make_paginated_response

router = APIRouter()


@router.post("/products/{product_id}/reviews/", response_model=Review, status_code=status.HTTP_201_CREATED)
async def create_review(
    product_id: int = Path(..., description="ID of the product to review"),
    review_data: ReviewCreate = ...,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a review for a specific product.
    
    Accessible by: User, Admin
    
    - **rating**: rating from 1 to 5
    - **comment**: optional review comment
    """
    # Check if product exists and is active
    product = await product_dao.get_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot review inactive product"
        )
    
    # Check if user has already reviewed this product
    has_reviewed = await review_dao.user_has_reviewed_product(db, current_user.id, product_id)
    if has_reviewed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You have already reviewed this product"
        )
    
    # Create review
    review_dict = review_data.model_dump()
    review_dict["product_id"] = product_id
    review_dict["author_id"] = current_user.id
    
    review = await review_dao.create_review(db, review_dict)
    
    # Return the review directly
    return review


@router.get("/products/{product_id}/reviews/")
async def get_product_reviews(
    product_id: int = Path(..., description="ID of the product"),
    skip: int = Query(0, ge=0, description="Number of reviews to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of reviews to return"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all reviews for a specific product.
    
    Accessible by: Public (no authentication required)
    
    Query parameters:
    - **skip**: Number of reviews to skip (pagination)
    - **limit**: Number of reviews to return (max 100)
    - **sort_by**: Field to sort by (created_at, rating)
    - **sort_order**: Sort order (asc or desc)
    """
    # Check if product exists
    product = await product_dao.get_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get reviews
    reviews = await review_dao.get_reviews_for_product(
        db=db,
        product_id=product_id,
        skip=skip,
        limit=limit,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    # 直接返回列表而不是分页响应，避免序列化问题
    return reviews


@router.get("/products/{product_id}/reviews/stats")
async def get_product_review_stats(
    product_id: int = Path(..., description="ID of the product"),
    db: AsyncSession = Depends(get_db)
):
    """
    Get review statistics for a product.
    
    Accessible by: Public (no authentication required)
    
    Returns:
    - Total number of reviews
    - Average rating
    - Rating distribution (1-5 stars)
    """
    # Check if product exists
    product = await product_dao.get_by_id(db, product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get statistics
    total_reviews = await review_dao.count_reviews_for_product(db, product_id)
    average_rating = await review_dao.get_average_rating_for_product(db, product_id)
    rating_distribution = await review_dao.get_rating_distribution_for_product(db, product_id)
    
    return {
        "product_id": product_id,
        "total_reviews": total_reviews,
        "average_rating": average_rating,
        "rating_distribution": rating_distribution
    }


@router.put("/reviews/{review_id}")
async def update_review(
    review_id: int,
    review_update: ReviewUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a review.
    
    Accessible by: Review author only (or admin)
    
    - **rating**: new rating from 1 to 5
    - **comment**: new review comment
    """
    # Get existing review directly from database
    from sqlalchemy import select
    from app.models.review import Review as ReviewModel
    
    result = await db.execute(
        select(ReviewModel).where(ReviewModel.id == review_id)
    )
    review = result.scalar_one_or_none()
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    # Check if user is the author or admin
    if review.author_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this review"
        )
    
    # Convert to dict and remove None values
    update_data = review_update.model_dump(exclude_unset=True)
    
    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields to update"
        )
    
    # Update fields directly
    try:
        for field, value in update_data.items():
            setattr(review, field, value)
        
        # Commit changes
        await db.commit()
        await db.refresh(review)
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update review: {str(e)}"
        )
    
    # Return simple dict to avoid any serialization issues
    return {
        "id": review.id,
        "rating": review.rating,
        "comment": review.comment,
        "product_id": review.product_id,
        "author_id": review.author_id,
        "created_at": str(review.created_at) if review.created_at else None,
        "updated_at": str(review.updated_at) if review.updated_at else None
    }


@router.delete("/reviews/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(
    review_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a review.
    
    Accessible by: Review author or admin
    """
    # Get existing review
    review = await review_dao.get_by_id(db, review_id)
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    # Check if user is the author or admin
    if review.author_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this review"
        )
    
    # Delete review
    success = await review_dao.delete_review(db, review_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete review"
        )


@router.get("/users/{user_id}/reviews")
async def get_user_reviews(
    user_id: int,
    skip: int = Query(0, ge=0, description="Number of reviews to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of reviews to return"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get reviews written by a specific user.
    
    Accessible by: User (own reviews) or Admin (any user's reviews)
    """
    # Check if user is requesting their own reviews or is admin
    if user_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view these reviews"
        )
    
    # Get user reviews
    reviews = await review_dao.get_reviews_by_user(
        db=db,
        author_id=user_id,
        skip=skip,
        limit=limit
    )
    
    # 返回简单列表避免序列化问题
    return reviews


@router.get("/reviews/{review_id}")
async def get_review_by_id(
    review_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific review by ID.
    
    Accessible by: Public (no authentication required)
    """
    review = await review_dao.get_by_id(db, review_id)
    
    if not review:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Review not found"
        )
    
    return review