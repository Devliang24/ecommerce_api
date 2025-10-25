from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import CartItem as CartItemORM
from app.db.models import Product as ProductORM


class CartRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def _get_cart_items(self, user_id: int) -> List[CartItemORM]:
        result = await self.session.execute(
            select(CartItemORM)
            .options(joinedload(CartItemORM.product))
            .where(CartItemORM.owner_id == user_id)
        )
        return result.scalars().all()

    async def get_cart(self, user_id: int) -> Dict[str, Any]:
        items = await self._get_cart_items(user_id)

        response_items = []
        total_price = 0.0
        for item in items:
            product = item.product
            subtotal = (product.price if product else 0.0) * item.quantity
            total_price += subtotal
            response_items.append(
                {
                    "product_id": item.product_id,
                    "product_name": product.name if product else None,
                    "product_price": product.price if product else None,
                    "quantity": item.quantity,
                    "subtotal": subtotal,
                }
            )

        return {
            "owner_id": user_id,
            "items": response_items,
            "total_price": total_price,
            "total_items": len(response_items),
        }

    async def get_item_quantity(self, user_id: int, product_id: int) -> int:
        result = await self.session.execute(
            select(CartItemORM)
            .where(CartItemORM.owner_id == user_id, CartItemORM.product_id == product_id)
        )
        item = result.scalars().first()
        return item.quantity if item else 0

    async def add_item(self, user_id: int, product_id: int, quantity: int) -> Dict[str, Any]:
        result = await self.session.execute(
            select(CartItemORM)
            .where(CartItemORM.owner_id == user_id, CartItemORM.product_id == product_id)
        )
        item = result.scalars().first()

        if item:
            item.quantity += quantity
        else:
            item = CartItemORM(owner_id=user_id, product_id=product_id, quantity=quantity)
            self.session.add(item)

        await self.session.commit()
        return await self.get_cart(user_id)

    async def remove_item(self, user_id: int, product_id: int) -> Dict[str, Any]:
        await self.session.execute(
            delete(CartItemORM)
            .where(CartItemORM.owner_id == user_id, CartItemORM.product_id == product_id)
        )
        await self.session.commit()
        return await self.get_cart(user_id)

    async def update_item_quantity(self, user_id: int, product_id: int, quantity: int) -> bool:
        result = await self.session.execute(
            select(CartItemORM)
            .where(CartItemORM.owner_id == user_id, CartItemORM.product_id == product_id)
        )
        item = result.scalars().first()
        if not item:
            return False

        if quantity == 0:
            await self.session.execute(
                delete(CartItemORM)
                .where(CartItemORM.owner_id == user_id, CartItemORM.product_id == product_id)
            )
        else:
            item.quantity = quantity

        await self.session.commit()
        return True

    async def clear_cart(self, user_id: int) -> bool:
        await self.session.execute(delete(CartItemORM).where(CartItemORM.owner_id == user_id))
        await self.session.commit()
        return True

    async def get_cart_items_for_checkout(self, user_id: int) -> List[Dict[str, Any]]:
        result = await self.session.execute(
            select(CartItemORM)
            .options(joinedload(CartItemORM.product))
            .where(CartItemORM.owner_id == user_id)
        )
        items = result.scalars().all()
        formatted = []
        for item in items:
            if not item.product:
                continue
            formatted.append(
                {
                    "product_id": item.product_id,
                    "product": {
                        "id": item.product.id,
                        "name": item.product.name,
                        "price": item.product.price,
                        "stock": item.product.stock,
                        "is_active": item.product.is_active,
                    },
                    "quantity": item.quantity,
                    "price": item.product.price,
                }
            )
        return formatted
