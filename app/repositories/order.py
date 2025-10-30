from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy import Select, delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import CartItem as CartItemORM
from app.db.models import Order as OrderORM
from app.db.models import OrderItem as OrderItemORM
from app.db.models import Product as ProductORM
from app.models.order import Order as OrderModel
from app.models.order import OrderItem as OrderItemModel


def _to_order_item_model(item: OrderItemORM) -> OrderItemModel:
    order_item = OrderItemModel(
        id=item.id,
        order_id=item.order_id,
        product_id=item.product_id,
        quantity=item.quantity,
        price_at_purchase=item.price_at_purchase,
        created_at=item.created_at,
    )
    if item.product:
        setattr(
            order_item,
            "product",
            {
                "id": item.product.id,
                "name": item.product.name,
                "description": item.product.description,
                "price": item.product.price,
                "stock": item.product.stock,
                "category_id": item.product.category_id,
                "is_active": item.product.is_active,
                "created_at": item.product.created_at,
                "updated_at": item.product.updated_at,
            },
        )
    return order_item


def _to_order_model(order: OrderORM) -> OrderModel:
    model = OrderModel(
        id=order.id,
        owner_id=order.owner_id,
        total_price=order.total_price,
        status=order.status,
        shipping_address=order.shipping_address,
        created_at=order.created_at,
        updated_at=order.updated_at,
    )
    setattr(model, "items", [_to_order_item_model(item) for item in order.items])
    return model


class OrderRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    def _order_query(self) -> Select:
        return select(OrderORM).options(
            joinedload(OrderORM.items).joinedload(OrderItemORM.product)
        )

    async def get_by_id(self, order_id: int) -> Optional[OrderModel]:
        stmt = (
            select(OrderORM)
            .options(joinedload(OrderORM.items).joinedload(OrderItemORM.product))
            .where(OrderORM.id == order_id)
        )
        result = await self.session.execute(stmt)
        order = result.scalars().unique().one_or_none()
        return _to_order_model(order) if order else None

    async def get_with_details(self, order_id: int) -> Optional[OrderModel]:
        return await self.get_by_id(order_id)

    async def create_order(self, user_id: int, order_data: dict) -> OrderModel:
        items_data = order_data.pop("items", [])
        db_order = OrderORM(owner_id=user_id, **order_data)
        self.session.add(db_order)
        await self.session.flush()

        for item in items_data:
            db_item = OrderItemORM(
                order_id=db_order.id,
                product_id=item["product_id"],
                quantity=item["quantity"],
                price_at_purchase=item["price_at_purchase"],
            )
            self.session.add(db_item)

        await self.session.commit()
        await self.session.refresh(db_order)
        return await self.get_by_id(db_order.id)

    async def update_order(self, order_id: int, update_data: dict) -> Optional[OrderModel]:
        order = await self.session.get(OrderORM, order_id)
        if not order:
            return None

        for key, value in update_data.items():
            setattr(order, key, value)

        await self.session.commit()
        await self.session.refresh(order)
        return await self.get_by_id(order.id)

    def _apply_filters(self, stmt: Select, **filters) -> Select:
        if filters.get("status"):
            stmt = stmt.where(OrderORM.status == filters["status"])
        if user_id := filters.get("user_id"):
            stmt = stmt.where(OrderORM.owner_id == user_id)
        return stmt

    def _apply_sorting(self, stmt: Select, sort_by: str = "created_at", sort_order: str = "desc") -> Select:
        """Apply sorting to the query"""
        sort_column = getattr(OrderORM, sort_by, OrderORM.created_at)
        if sort_order.lower() == "asc":
            stmt = stmt.order_by(sort_column.asc())
        else:
            stmt = stmt.order_by(sort_column.desc())
        return stmt

    async def get_user_orders(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        **filters,
    ) -> List[OrderModel]:
        stmt = self._order_query()
        stmt = self._apply_filters(stmt, user_id=user_id, **filters)
        stmt = self._apply_sorting(stmt, sort_by, sort_order)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return [_to_order_model(order) for order in result.scalars().unique().all()]

    async def get_all_orders(
        self,
        skip: int = 0,
        limit: int = 20,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        **filters,
    ) -> List[OrderModel]:
        stmt = self._order_query()
        stmt = self._apply_filters(stmt, **filters)
        stmt = self._apply_sorting(stmt, sort_by, sort_order)
        stmt = stmt.offset(skip).limit(limit)
        result = await self.session.execute(stmt)
        return [_to_order_model(order) for order in result.scalars().unique().all()]

    async def count_user_orders(self, user_id: int, **filters) -> int:
        stmt = select(func.count(OrderORM.id))
        stmt = self._apply_filters(stmt, user_id=user_id, **filters)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def count_all_orders(self, **filters) -> int:
        stmt = select(func.count(OrderORM.id))
        stmt = self._apply_filters(stmt, **filters)
        result = await self.session.execute(stmt)
        return int(result.scalar_one())

    async def checkout_from_cart(self, user_id: int, shipping_address: str) -> Dict[str, Any]:
        result = await self.session.execute(
            select(CartItemORM)
            .options(joinedload(CartItemORM.product))
            .where(CartItemORM.owner_id == user_id)
        )
        cart_items = result.scalars().all()

        if not cart_items:
            return {"success": False, "error": "购物车为空"}

        total_price = 0.0
        order_items_payload = []

        for item in cart_items:
            product: ProductORM | None = item.product
            if product is None:
                return {"success": False, "error": f"产品 ID {item.product_id} 不存在"}
            if not product.is_active:
                return {"success": False, "error": f"产品 {product.name} 已下架"}
            if product.stock < item.quantity:
                return {"success": False, "error": f"产品 {product.name} 库存不足"}

            subtotal = product.price * item.quantity
            total_price += subtotal
            order_items_payload.append(
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "price_at_purchase": product.price,
                }
            )

        order = await self.create_order(
            user_id=user_id,
            order_data={
                "total_price": total_price,
                "shipping_address": shipping_address,
                "status": "pending",
                "items": order_items_payload,
            },
        )

        for payload in order_items_payload:
            product = await self.session.get(ProductORM, payload["product_id"])
            if product:
                product.stock -= payload["quantity"]

        from sqlalchemy import delete

        await self.session.execute(
            delete(CartItemORM).where(CartItemORM.owner_id == user_id)
        )
        await self.session.commit()

        return {"success": True, "order_id": order.id, "total_price": total_price, "warnings": []}
