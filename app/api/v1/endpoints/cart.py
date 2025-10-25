from typing import Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps_loader import (
    get_cart_repository,
    get_product_repository,
)
from app.api.deps import get_current_user
from app.schemas.cart import Cart, CartItemCreate, CartItemUpdate
from app.models.user import User
from app.core.utils import make_response
from app.repositories.cart import CartRepository
from app.repositories.product import ProductRepository

router = APIRouter()


@router.get("/")
async def get_cart(
    current_user: User = Depends(get_current_user),
    cart_repo: CartRepository = Depends(get_cart_repository),
) -> Dict[str, Any]:
    """
    Get the current user's shopping cart.

    Accessible by: User, Admin

    Returns the cart with all items, including product details and calculated totals.
    """
    cart = await cart_repo.get_cart(current_user.id)
    return make_response(
        success=True,
        code=200,
        message="获取购物车成功",
        data=cart
    )


@router.post("/items", status_code=status.HTTP_201_CREATED)
async def add_item_to_cart(
    item: CartItemCreate,
    current_user: User = Depends(get_current_user),
    cart_repo: CartRepository = Depends(get_cart_repository),
    product_repo: ProductRepository = Depends(get_product_repository),
) -> Dict[str, Any]:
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
            detail="数量必须为正数"
        )

    # Check if product exists and is active
    product = await product_repo.get_by_id(item.product_id)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="商品不存在"
        )

    if not product.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="商品已下架"
        )

    # Check stock availability
    current_cart_quantity = await cart_repo.get_item_quantity(current_user.id, item.product_id)
    total_requested = current_cart_quantity + item.quantity

    if total_requested > product.stock:
        available = product.stock - current_cart_quantity
        if available <= 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="商品库存不足"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"只能再添加 {available} 件商品"
            )

    # Add item to cart
    cart = await cart_repo.add_item(current_user.id, item.product_id, item.quantity)

    return make_response(
        success=True,
        code=201,
        message="添加商品到购物车成功",
        data=cart
    )


# 兼容旧版/测试用快捷路由：添加商品到购物车
@router.post("/add", status_code=status.HTTP_201_CREATED)
async def add_item_compat(
    item: CartItemCreate,
    current_user: User = Depends(get_current_user),
    cart_repo: CartRepository = Depends(get_cart_repository),
    product_repo: ProductRepository = Depends(get_product_repository),
):
    # 直接复用主逻辑
    return await add_item_to_cart(
        item=item,
        current_user=current_user,
        cart_repo=cart_repo,
        product_repo=product_repo,
    )


@router.delete("/items/{product_id}")
async def remove_item_from_cart(
    product_id: int,
    current_user: User = Depends(get_current_user),
    cart_repo: CartRepository = Depends(get_cart_repository),
) -> Dict[str, Any]:
    """
    Remove an item from the shopping cart.

    Accessible by: User, Admin
    """
    # Check if item exists in cart
    current_quantity = await cart_repo.get_item_quantity(current_user.id, product_id)
    if current_quantity == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="购物车中没有该商品"
        )

    # Remove item from cart
    cart = await cart_repo.remove_item(current_user.id, product_id)
    return make_response(
        success=True,
        code=200,
        message="从购物车移除商品成功",
        data=cart
    )


# 兼容旧版/测试用快捷路由：从购物车移除商品
@router.delete("/remove/{product_id}")
async def remove_item_compat(
    product_id: int,
    current_user: User = Depends(get_current_user),
    cart_repo: CartRepository = Depends(get_cart_repository),
):
    return await remove_item_from_cart(
        product_id=product_id,
        current_user=current_user,
        cart_repo=cart_repo,
    )


@router.put("/items/{product_id}")
async def update_item_quantity(
    product_id: int,
    item_update: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    cart_repo: CartRepository = Depends(get_cart_repository),
    product_repo: ProductRepository = Depends(get_product_repository),
) -> Dict[str, Any]:
    """
    Update item quantity in the shopping cart.

    Accessible by: User, Admin

    - **quantity**: new quantity (must be positive)

    If quantity is 0, the item will be removed from cart.
    """
    # Validate quantity
    if item_update.quantity < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="数量不能为负数"
        )

    # Check if item exists in cart
    current_quantity = await cart_repo.get_item_quantity(current_user.id, product_id)
    if current_quantity == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="购物车中没有该商品"
        )

    # If quantity is 0, remove the item
    if item_update.quantity == 0:
        cart = await cart_repo.remove_item(current_user.id, product_id)
    else:
        # Check product availability and stock
        product = await product_repo.get_by_id(product_id)
        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="商品不存在"
            )

        if not product.is_active:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="商品已下架"
            )

        # Check stock availability
        if item_update.quantity > product.stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"库存仅剩 {product.stock} 件"
            )

        # Update item quantity
        success = await cart_repo.update_item_quantity(current_user.id, product_id, item_update.quantity)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="更新商品数量失败"
            )

    # Return updated cart
    cart = await cart_repo.get_cart(current_user.id)
    return make_response(
        success=True,
        code=200,
        message="更新购物车成功",
        data=cart
    )
