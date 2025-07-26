from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dao.order import order_dao
from app.api.deps import get_current_user, get_current_admin_user
from app.schemas.order import Order, CheckoutRequest, OrderUpdate
from app.models.user import User
from app.core.utils import make_response, make_paginated_response

router = APIRouter()


@router.post("/checkout", status_code=status.HTTP_201_CREATED)
async def checkout_cart(
    checkout_data: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Checkout items from cart to create an order.
    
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
    checkout_result = await order_dao.checkout_from_cart(
        db=db,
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


@router.get("/")
async def get_user_orders(
    skip: int = Query(0, ge=0, description="Number of orders to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of orders to return"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by order status"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get current user's order history.
    
    Accessible by: User, Admin (own orders)
    
    Query parameters:
    - **skip**: Number of orders to skip (pagination)
    - **limit**: Number of orders to return (max 100)
    - **status**: Filter by order status (pending, confirmed, shipped, delivered, cancelled)
    - **sort_by**: Field to sort by (created_at, total_price, status)
    - **sort_order**: Sort order (asc or desc)
    """
    # Validate status filter
    if status_filter:
        valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        if status_filter not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
    
    # Get user orders
    orders = await order_dao.get_user_orders(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status_filter,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    total_count = await order_dao.count_user_orders(db, current_user.id, status_filter)
    
    return make_paginated_response(
        items=orders,
        total=total_count,
        page=(skip // limit) + 1,
        page_size=limit,
        message="获取订单列表成功"
    )


@router.get("/all")
async def get_all_orders(
    skip: int = Query(0, ge=0, description="Number of orders to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of orders to return"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by order status"),
    sort_by: str = Query("created_at", description="Field to sort by"),
    sort_order: str = Query("desc", regex="^(asc|desc)$", description="Sort order"),
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get all orders (admin only).
    
    Accessible by: Admin only
    
    Query parameters:
    - **skip**: Number of orders to skip (pagination)
    - **limit**: Number of orders to return (max 100)
    - **status**: Filter by order status
    - **sort_by**: Field to sort by (created_at, total_price, status)
    - **sort_order**: Sort order (asc or desc)
    """
    # Validate status filter
    if status_filter:
        valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
        if status_filter not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
    
    # Get all orders
    orders = await order_dao.get_all_orders(
        db=db,
        skip=skip,
        limit=limit,
        status=status_filter,
        sort_by=sort_by,
        sort_order=sort_order
    )
    
    total_count = await order_dao.count_all_orders(db, status_filter)
    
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
    db: AsyncSession = Depends(get_db)
):
    """
    Get order details by ID.
    
    Accessible by: User (own orders), Admin (any order)
    """
    # Get order with full details
    order = await order_dao.get_with_details(db, order_id)
    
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


@router.patch("/{order_id}/status")
async def update_order_status(
    order_id: int,
    status_update: OrderUpdate,
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update order status.
    
    Accessible by: Admin only
    
    - **status**: new order status (pending, confirmed, shipped, delivered, cancelled)
    
    Special behavior:
    - Cancelling an order will restore product stock
    """
    # Validate status
    valid_statuses = ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    if status_update.status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
        )
    
    # Update order status
    updated_order = await order_dao.update_order_status(
        db=db,
        order_id=order_id,
        new_status=status_update.status,
        admin_user_id=current_admin.id
    )
    
    if not updated_order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Get updated order with details
    order_with_details = await order_dao.get_with_details(db, order_id)
    return make_response(
        success=True,
        code=200,
        message="订单状态更新成功",
        data=order_with_details
    )


@router.get("/stats/summary")
async def get_order_statistics(
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get order statistics (admin dashboard).
    
    Accessible by: Admin only
    
    Returns:
    - Total number of orders
    - Total revenue
    - Average order value
    - Order status distribution
    """
    stats = await order_dao.get_order_statistics(db)
    return make_response(
        success=True,
        code=200,
        message="获取订单统计成功",
        data=stats
    )


@router.get("/stats/user/{user_id}")
async def get_user_order_statistics(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get order statistics for a specific user.
    
    Accessible by: User (own stats), Admin (any user's stats)
    """
    # Check authorization
    if current_user.role != "admin" and user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view these statistics"
        )
    
    stats = await order_dao.get_order_statistics(db, user_id=user_id)
    return make_response(
        success=True,
        code=200,
        message="获取订单统计成功",
        data=stats
    )


@router.get("/admin/recent")
async def get_recent_orders(
    limit: int = Query(10, ge=1, le=50, description="Number of recent orders to return"),
    current_admin: User = Depends(get_current_admin_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get recent orders (admin dashboard).
    
    Accessible by: Admin only
    
    Returns the most recent orders for admin dashboard overview.
    """
    orders = await order_dao.get_recent_orders(db, limit=limit)
    
    return make_response(
        success=True,
        code=200,
        message="获取最近订单成功",
        data=orders
    )


@router.post("/{order_id}/cancel")
async def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Cancel an order.
    
    Accessible by: Order owner, Admin
    
    Orders can only be cancelled if they are in 'pending' or 'confirmed' status.
    Cancelling will restore product stock.
    """
    # Get order
    order = await order_dao.get_by_id(db, order_id)
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Order not found"
        )
    
    # Check authorization
    if current_user.role != "admin" and order.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to cancel this order"
        )
    
    # Check if order can be cancelled
    if order.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot cancel order with status '{order.status}'"
        )
    
    # Cancel order
    updated_order = await order_dao.update_order_status(
        db=db,
        order_id=order_id,
        new_status="cancelled",
        admin_user_id=current_user.id if current_user.role == "admin" else None
    )
    
    # Get updated order with details
    order_with_details = await order_dao.get_with_details(db, order_id)
    return make_response(
        success=True,
        code=200,
        message="订单状态更新成功",
        data=order_with_details
    )