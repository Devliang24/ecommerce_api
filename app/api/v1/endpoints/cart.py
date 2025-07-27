from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.deps_loader import get_db, cart_dao, product_dao
from app.api.deps import get_current_user
from app.schemas.cart import Cart, CartItemCreate
from app.models.user import User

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