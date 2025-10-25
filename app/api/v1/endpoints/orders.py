from typing import Any, Dict, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.core.deps_loader import get_order_repository
from app.api.deps import get_current_user, get_current_admin_user
from app.schemas.order import CheckoutRequest
from app.models.user import User
from app.core.utils import make_response, make_paginated_response
from app.repositories.order import OrderRepository

router = APIRouter()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_order(
    checkout_data: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    order_repo: OrderRepository = Depends(get_order_repository),
):
    """
    Create a new order from cart items.
    
    Accessible by: User, Admin
    
    - **shipping_address**: delivery address for the order
    
    This endpoint performs the complete checkout process:
    1. Validates cart items
    2. Checks inventory availability
    3. Creates order with items
    4. Decreases product stock
    5. Clears the cart
    
    Returns order details or error information.
    """
    # Validate shipping address
    if not checkout_data.shipping_address or not checkout_data.shipping_address.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Shipping address is required"
        )
    
    # Perform checkout
    checkout_result = await order_repo.checkout_from_cart(
        user_id=current_user.id,
        shipping_address=checkout_data.shipping_address.strip()
    )
    
    if not checkout_result["success"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=checkout_result["error"],
            headers={"X-Error-Details": str(checkout_result.get("details", []))}
        )
    
    return make_response(
        success=True,
        code=201,
        message="订单创建成功",
        data={
            "order_id": checkout_result["order_id"],
            "total_price": checkout_result["total_price"],
            "warnings": checkout_result.get("warnings", [])
        }
    )


@router.post("/checkout", status_code=status.HTTP_201_CREATED)
async def checkout_order(
    checkout_data: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    order_repo: OrderRepository = Depends(get_order_repository),
):
    """
    Checkout from cart and return full order details (兼容测试/旧版路由)。
    """
    if not checkout_data.shipping_address or not checkout_data.shipping_address.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Shipping address is required")

    result = await order_repo.checkout_from_cart(user_id=current_user.id, shipping_address=checkout_data.shipping_address.strip())
    if not result["success"]:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=result["error"]) 

    order = await order_repo.get_with_details(result["order_id"])
    return make_response(success=True, code=201, message="订单创建成功", data=order)


@router.get("/")
async def get_orders(
    skip: int = Query(0, ge=0, description="Number of orders to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of orders to return"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by order status"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    scope: str = Query("user", regex="^(user|all)$", description="Order scope: 'user' for own orders, 'all' for all orders (admin only)"),
    current_user: User = Depends(get_current_user),
    order_repo: OrderRepository = Depends(get_order_repository),
):
    """
    Get orders based on user role and scope.
    
    Accessible by: User (own orders), Admin (own or all orders)
    
    Query parameters:
    - **skip**: Number of orders to skip (pagination)
    - **limit**: Number of orders to return (max 100)
    - **status**: Filter by order status (pending, confirmed, shipped, delivered, cancelled)
    - **sort_by**: Field to sort by (created_at, total_price, status)
    - **sort_order**: Sort order (asc or desc)
    - **scope**: 'user' for own orders, 'all' for all orders (admin only)
    """
    # Validate status filter
    if status_filter:
        valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        if status_filter not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
    
    # Check if user can access all orders
    if scope == "all" and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin users can access all orders"
        )
    
    # Get orders based on scope
    if scope == "all":
        orders = await order_repo.get_all_orders(
            skip=skip,
            limit=limit,
            status=status_filter,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total_count = await order_repo.count_all_orders(status=status_filter)
        message = "获取全部订单列表成功"
    else:
        orders = await order_repo.get_user_orders(
            user_id=current_user.id,
            skip=skip,
            limit=limit,
            status=status_filter,
            sort_by=sort_by,
            sort_order=sort_order
        )
        total_count = await order_repo.count_user_orders(current_user.id, status=status_filter)
        message = "获取订单列表成功"
    
    return make_paginated_response(
        items=orders,
        total=total_count,
        page=(skip // limit) + 1,
        page_size=limit,
        message=message
    )


@router.get("/admin/all")
async def admin_get_all_orders(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc", regex="^(asc|desc)$"),
    current_admin: User = Depends(get_current_admin_user),
    order_repo: OrderRepository = Depends(get_order_repository),
):
    """
    Admin-only: get all orders (兼容测试/旧版路由)。
    """
    orders = await order_repo.get_all_orders(
        skip=skip,
        limit=limit,
        status=status_filter,
        sort_by=sort_by,
        sort_order=sort_order,
    )
    total_count = await order_repo.count_all_orders(status=status_filter)
    return make_paginated_response(
        items=orders,
        total=total_count,
        page=(skip // limit) + 1,
        page_size=limit,
        message="获取全部订单列表成功"
    )




@router.get("/{order_id}")
async def get_order_by_id(
    order_id: int,
    current_user: User = Depends(get_current_user),
    order_repo: OrderRepository = Depends(get_order_repository),
) -> Dict[str, Any]:
    """
    Get order details by ID.
    
    Accessible by: User (own orders), Admin (any order)
    """
    # Get order with full details
    order = await order_repo.get_with_details(order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check if user can access this order
    if current_user.role != "admin" and order.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this order"
        )
    
    return make_response(
        success=True,
        code=200,
        message="获取订单详情成功",
        data=order
    )
