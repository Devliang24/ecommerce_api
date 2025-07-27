from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps_loader import get_db, product_dao, category_dao
from app.api.deps import get_current_admin_user
from app.schemas.product import ProductCreate
from app.models.user import User
from app.core.utils import make_response, make_paginated_response

router = APIRouter()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_product(
    product_data: ProductCreate,
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Create a new product.
    
    Accessible by: Admin only
    
    - **name**: product name
    - **description**: product description
    - **price**: product price (must be positive)
    - **stock**: initial stock quantity
    - **category_id**: ID of the category this product belongs to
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
    category = await category_dao.get_by_id(db, product_data.category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Category not found"
        )
    
    # Create product
    product_dict = product_data.model_dump()
    product = await product_dao.create_product(db, product_dict)
    
    # Get product with category for response
    product_with_category = await product_dao.get_with_category(db, product.id)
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
    db: AsyncSession = Depends(get_db)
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
    products = await product_dao.get_products_with_filters(
        db=db,
        skip=skip,
        limit=limit,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    # Get total count for pagination
    total_count = await product_dao.count_products_with_filters(
        db=db,
        category_id=category_id,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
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
    db: AsyncSession = Depends(get_db)
):
    """
    Get product by ID with category information.
    
    Accessible by: Public (no authentication required)
    
    This endpoint is heavily cached for performance.
    """
    product = await product_dao.get_with_category(db, product_id)
    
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


@router.get("/search/{search_term}")
async def search_products(
    search_term: str,
    skip: int = Query(0, ge=0, description="Number of products to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of products to return"),
    db: AsyncSession = Depends(get_db)
):
    """
    Search products by name or description.
    
    Accessible by: Public (no authentication required)
    """
    if len(search_term.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search term must be at least 2 characters long"
        )
    
    products = await product_dao.search_products(db, search_term.strip(), skip, limit)
    total_count = await product_dao.count_search_results(db, search_term.strip())
    
    return make_paginated_response(
        items=products,
        total=total_count,
        page=(skip // limit) + 1,
        page_size=limit,
        message="搜索产品成功"
    )