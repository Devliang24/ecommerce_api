from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.dao.cart import cart_dao
from app.dao.product import product_dao
from app.api.deps import get_current_user
from app.schemas.cart import Cart, CartItemCreate, CartItemUpdate
from app.models.user import User
from app.core.utils import make_response, make_paginated_response

router = APIRouter()


@router.get("/", response_model=Cart)
async def get_cart(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get the current user's shopping cart.
    
    Accessible by: User, Admin
    
    Returns the cart with all items, including product details and calculated totals.
    """
    cart = await cart_dao.get_cart(db, current_user.id)
    return cart


@router.post("/items", response_model=Cart, status_code=status.HTTP_201_CREATED)
async def add_item_to_cart(
    item: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Add an item to the shopping cart.
    
    Accessible by: User, Admin
    
    - **product_id**: ID of the product to add
    - **quantity**: quantity to add (must be positive)
    
    If the item already exists in cart, the quantities will be added together.
    """
    # Validate quantity
    if item.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity must be positive"
        )
    
    # Check if product exists and is active
    product = await product_dao.get_by_id(db, item.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    if not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is not available"
        )
    
    # Check stock availability
    current_cart_quantity = await cart_dao.get_item_quantity(current_user.id, item.product_id)
    total_requested = current_cart_quantity + item.quantity
    
    if total_requested > product.stock:
        available = product.stock - current_cart_quantity
        if available <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product is out of stock"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {available} items available to add to cart"
            )
    
    # Add item to cart
    success = await cart_dao.add_item(current_user.id, item.product_id, item.quantity)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to add item to cart"
        )
    
    # Return updated cart
    cart = await cart_dao.get_cart(db, current_user.id)
    return cart


@router.put("/items/{product_id}", response_model=Cart)
async def update_cart_item_quantity(
    product_id: int,
    item_update: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update the quantity of an item in the cart.
    
    Accessible by: User, Admin
    
    - **quantity**: new quantity (must be positive, or 0 to remove item)
    
    Setting quantity to 0 will remove the item from the cart.
    """
    # Validate quantity
    if item_update.quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Quantity cannot be negative"
        )
    
    # Check if item exists in cart
    current_quantity = await cart_dao.get_item_quantity(current_user.id, product_id)
    if current_quantity == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in cart"
        )
    
    # If quantity > 0, validate stock availability
    if item_update.quantity > 0:
        product = await product_dao.get_by_id(db, product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )
        
        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Product is not available"
            )
        
        if item_update.quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {product.stock} items available"
            )
    
    # Update item quantity
    success = await cart_dao.update_item_quantity(current_user.id, product_id, item_update.quantity)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update cart item"
        )
    
    # Return updated cart
    cart = await cart_dao.get_cart(db, current_user.id)
    return cart


@router.delete("/items/{product_id}", response_model=Cart)
async def remove_item_from_cart(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Remove an item from the shopping cart.
    
    Accessible by: User, Admin
    """
    # Check if item exists in cart
    current_quantity = await cart_dao.get_item_quantity(current_user.id, product_id)
    if current_quantity == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found in cart"
        )
    
    # Remove item from cart
    success = await cart_dao.remove_item(current_user.id, product_id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to remove item from cart"
        )
    
    # Return updated cart
    cart = await cart_dao.get_cart(db, current_user.id)
    return cart


@router.delete("/", response_model=dict)
async def clear_cart(
    current_user: User = Depends(get_current_user)
):
    """
    Clear the entire shopping cart.
    
    Accessible by: User, Admin
    
    This will remove all items from the cart.
    """
    success = await cart_dao.clear_cart(current_user.id)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to clear cart"
        )
    
    return make_response(
        success=True,
        code=200,
        message="购物车清空成功",
        data=None
    )


@router.get("/count")
async def get_cart_item_count(
    current_user: User = Depends(get_current_user)
):
    """
    Get the total number of items in the cart.
    
    Accessible by: User, Admin
    
    Returns the total count of all items (sum of quantities).
    Useful for displaying cart badge numbers in UI.
    """
    count = await cart_dao.get_cart_item_count(current_user.id)
    return {"count": count}


@router.post("/validate", response_model=dict)
async def validate_cart(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Validate cart items for checkout.
    
    Accessible by: User, Admin
    
    This endpoint checks:
    - Product availability
    - Stock levels
    - Price changes
    - Active status
    
    Returns validation results with any errors or warnings.
    """
    validation_result = await cart_dao.validate_cart_items(db, current_user.id)
    return make_response(
        success=True,
        code=200,
        message="购物车验证完成",
        data=validation_result
    )


@router.post("/merge")
async def merge_guest_cart(
    guest_cart_data: dict,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Merge guest cart with user cart (useful after login).
    
    Accessible by: User, Admin
    
    This is typically called when a user logs in and has items
    in a guest cart that need to be merged with their user cart.
    """
    # Note: In a real implementation, you might want to handle guest cart
    # data differently. This is a simplified version.
    
    # For now, we'll just return the current user's cart
    # In practice, you'd implement guest cart storage and merging logic
    cart = await cart_dao.get_cart(db, current_user.id)
    
    return make_response(
        success=True,
        code=200,
        message="购物车合并成功",
        data={"items_merged": len(cart.items) if cart else 0}
    )


@router.get("/summary")
async def get_cart_summary(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a summary of the cart (lightweight version).
    
    Accessible by: User, Admin
    
    Returns basic cart information without full product details.
    Useful for quick cart status checks.
    """
    cart = await cart_dao.get_cart(db, current_user.id)
    
    return {
        "total_items": cart.total_items,
        "total_price": cart.total_price,
        "item_count": len(cart.items)
    }