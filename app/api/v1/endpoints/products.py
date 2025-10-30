from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.core.deps_loader import (
    get_category_repository,
    get_product_repository,
)
from app.api.deps import get_current_admin_user
from app.schemas.product import ProductCreate
from app.schemas.product_search import ProductSearchRequest, ProductQuickSearchRequest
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






@router.post("/search", summary="Advanced Product Search")
async def search_products_post(
    search_request: ProductSearchRequest,
    product_repo: ProductRepository = Depends(get_product_repository),
):
    """
    Advanced product search with complex filtering using POST request.

    **Preferred for complex searches** with multiple filters, long search terms,
    or when URL length limitations are a concern.

    **Request Body:**
    - **search**: Search term for product name and description (max 500 chars)
    - **category_id**: Filter by specific category
    - **min_price/max_price**: Price range filters
    - **in_stock**: Filter by stock availability
    - **sort_by/sort_order**: Sorting options
    - **skip/limit**: Pagination parameters

    **Advantages over GET:**
    - No URL length limitations
    - Better handling of special characters and international text
    - Cleaner request structure for complex filters
    - More secure for sensitive search terms

    **Responses:**
    - **200**: Search completed successfully
    - **400**: Invalid search parameters
    """
    # Validate price range
    if (search_request.min_price is not None and
        search_request.max_price is not None and
        search_request.min_price > search_request.max_price):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="min_price cannot be greater than max_price"
        )

    # Get products with filters
    products = await product_repo.get_products(
        skip=search_request.skip,
        limit=search_request.limit,
        category_id=search_request.category_id,
        min_price=search_request.min_price,
        max_price=search_request.max_price,
        in_stock_only=search_request.in_stock,
        search=search_request.search,
        sort_by=search_request.sort_by,
        sort_order=search_request.sort_order.value
    )

    # Get total count for pagination
    total_count = await product_repo.count_products(
        category_id=search_request.category_id,
        min_price=search_request.min_price,
        max_price=search_request.max_price,
        in_stock_only=search_request.in_stock,
        search=search_request.search
    )

    return make_paginated_response(
        items=products,
        total=total_count,
        page=(search_request.skip // search_request.limit) + 1,
        page_size=search_request.limit,
        message="产品搜索成功"
    )


@router.post("/quick-search", summary="Quick Product Search")
async def quick_search_products_post(
    search_request: ProductQuickSearchRequest,
    product_repo: ProductRepository = Depends(get_product_repository),
):
    """
    Quick product search by keyword using POST request.

    **Ideal for search bars** with potentially long search terms or special characters.

    **Request Body:**
    - **q**: Search keyword (1-500 characters)
    - **skip/limit**: Pagination parameters

    **Advantages over GET:**
    - Handles long search terms without URL length limits
    - Better support for special characters and international text
    - Cleaner URL structure

    **Responses:**
    - **200**: Search completed successfully
    - **400**: Invalid search parameters
    """
    items = await product_repo.search_products(
        search_request.q,
        skip=search_request.skip,
        limit=search_request.limit
    )
    total = await product_repo.count_search_results(search_request.q)
    return make_paginated_response(
        items=items,
        total=total,
        page=(search_request.skip // search_request.limit) + 1,
        page_size=search_request.limit,
        message="快速搜索产品成功"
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
