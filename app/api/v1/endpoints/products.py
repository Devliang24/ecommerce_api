from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.core.deps_loader import (
    get_category_repository,
    get_product_repository,
)
from app.api.deps import get_current_admin_user
from app.schemas.product import ProductCreate
from app.models.user import User
from app.core.utils import make_response, make_paginated_response
from app.repositories.category import CategoryRepository
from app.repositories.product import ProductRepository

router = APIRouter()

# Response examples for documentation
admin_required_responses = {
    403: {
        "description": "Forbidden - Admin role required",
        "content": {
            "application/json": {
                "example": {
                    "success": False,
                    "code": 403,
                    "message": "Not enough permissions",
                    "timestamp": "2025-09-02T10:00:00.000000",
                    "request_id": "abc12345"
                }
            }
        }
    }
}


@router.post("/", status_code=status.HTTP_201_CREATED, summary="[Admin Only] Create Product", responses=admin_required_responses)
async def create_product(
    product_data: ProductCreate,
    current_admin: User = Depends(get_current_admin_user),
    product_repo: ProductRepository = Depends(get_product_repository),
    category_repo: CategoryRepository = Depends(get_category_repository),
):
    """
    Create a new product - **REQUIRES ADMIN ROLE**
    
    ⚠️ **Authorization Required**: Admin role only
    
    Regular users will receive 403 Forbidden error.
    
    **Request Body:**
    - **name**: product name
    - **description**: product description
    - **price**: product price (must be positive)
    - **stock**: initial stock quantity
    - **category_id**: ID of the category this product belongs to
    
    **Responses:**
    - **201**: Product created successfully
    - **403**: Forbidden - Admin role required
    - **400**: Bad request - Invalid data
    - **401**: Unauthorized - Invalid credentials
    """
    # Validate price
    if product_data.price <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Price must be positive"
        )
    
    # Validate stock
    if product_data.stock < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Stock cannot be negative"
        )
    
    # Check if category exists
    category = await category_repo.get_by_id(product_data.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found"
        )
    
    # Create product
    product_dict = product_data.model_dump()
    product = await product_repo.create_product(product_dict)
    
    # Get product with category for response
    product_with_category = await product_repo.get_by_id(product.id)
    return make_response(
        success=True,
        code=201,
        message="产品创建成功",
        data=product_with_category
    )


@router.get("/")
async def get_products(
    skip: int = Query(0, ge=0, description="Number of products to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of products to return"),
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price filter"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price filter"),
    in_stock: Optional[bool] = Query(None, description="Filter by stock availability"),
    search: Optional[str] = Query(None, description="Search in product name and description"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),

    product_repo: ProductRepository = Depends(get_product_repository),
):
    """
    Get products with advanced filtering and pagination.
    
    Accessible by: Public (no authentication required)
    
    Query parameters:
    - **skip**: Number of products to skip (pagination)
    - **limit**: Number of products to return (max 100)
    - **category_id**: Filter by specific category
    - **min_price**: Minimum price filter
    - **max_price**: Maximum price filter
    - **in_stock**: Filter by stock availability (true/false)
    - **search**: Search in product name and description
    - **sort_by**: Field to sort by (name, price, created_at, stock)
    - **sort_order**: Sort order (asc or desc)
    """
    # Validate price range
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_price cannot be greater than max_price"
        )
    
    # Get products with filters
    products = await product_repo.get_products(
        skip=skip,
        limit=limit,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        in_stock_only=in_stock,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    # Get total count for pagination
    total_count = await product_repo.count_products(
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        in_stock_only=in_stock,
        search=search
    )
    
    return make_paginated_response(
        items=products,
        total=total_count,
        page=(skip // limit) + 1,
        page_size=limit,
        message="获取产品列表成功"
    )


@router.get("/{product_id}")
async def get_product_by_id(
    product_id: int,
    product_repo: ProductRepository = Depends(get_product_repository),
):
    """
    Get product by ID with category information.
    
    Accessible by: Public (no authentication required)
    
    This endpoint is heavily cached for performance.
    """
    product = await product_repo.get_by_id(product_id)
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not available"
        )
    
    return make_response(
        success=True,
        code=200,
        message="获取产品详情成功",
        data=product
    )


@router.get("/search")
async def search_products(
    q: str = Query("", description="Search keyword"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    product_repo: ProductRepository = Depends(get_product_repository),
):
    """
    Search products by keyword in name and description.
    """
    items = await product_repo.search_products(q, skip=skip, limit=limit)
    total = await product_repo.count_search_results(q)
    return make_paginated_response(
        items=items,
        total=total,
        page=(skip // limit) + 1,
        page_size=limit,
        message="搜索产品成功"
    )
