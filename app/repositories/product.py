from __future__ import annotations

from typing import List, Optional

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db.models import Category as CategoryORM
from app.db.models import Product as ProductORM
from app.models.category import Category as CategoryModel
from app.models.product import Product as ProductModel


def _to_category_model(category: CategoryORM | None) -> CategoryModel | None:
    if not category:
        return None
    return CategoryModel(
        id=category.id,
        name=category.name,
        description=category.description,
        created_at=category.created_at,
        updated_at=category.updated_at,
    )


def _to_product_model(product: ProductORM) -> ProductModel:
    model = ProductModel(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        category_id=product.category_id or 0,
        is_active=product.is_active,
        created_at=product.created_at,
        updated_at=product.updated_at,
    )
    category_model = _to_category_model(product.category)
    if category_model:
        setattr(model, "category", category_model)
    return model


class ProductRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, product_id: int) -> Optional[ProductModel]:
        product = await self.session.get(
            ProductORM,
            product_id,
            options=[joinedload(ProductORM.category)],
        )
        return _to_product_model(product) if product else None

    async def create_product(self, product_data: dict) -> ProductModel:
        db_product = ProductORM(**product_data)
        self.session.add(db_product)
        await self.session.commit()
        await self.session.refresh(db_product)
        await self.session.refresh(db_product, attribute_names=["category"])
        return _to_product_model(db_product)

    async def update_product(self, product_id: int, update_data: dict) -> Optional[ProductModel]:
        product = await self.session.get(ProductORM, product_id)
        if not product:
            return None

        for key, value in update_data.items():
            setattr(product, key, value)

        await self.session.commit()
        await self.session.refresh(product)
        await self.session.refresh(product, attribute_names=["category"])
        return _to_product_model(product)

    async def delete_product(self, product_id: int) -> bool:
        product = await self.session.get(ProductORM, product_id)
        if not product:
            return False

        await self.session.delete(product)
        await self.session.commit()
        return True

    async def _apply_filters(self, stmt: Select, **filters) -> Select:
        if filters.get("category_id"):
            stmt = stmt.where(ProductORM.category_id == filters["category_id"])
        if filters.get("min_price") is not None:
            stmt = stmt.where(ProductORM.price >= filters["min_price"])
        if filters.get("max_price") is not None:
            stmt = stmt.where(ProductORM.price <= filters["max_price"])
        if filters.get("in_stock_only"):
            stmt = stmt.where(ProductORM.stock > 0)
        if filters.get("search"):
            like_term = f"%{filters['search'].lower()}%"
            stmt = stmt.where(
                func.lower(ProductORM.name).like(like_term)
                | func.lower(ProductORM.description).like(like_term)
            )
        return stmt

    async def get_products(self, skip: int = 0, limit: int = 20, **filters) -> List[ProductModel]:
        stmt = select(ProductORM).options(joinedload(ProductORM.category))
        stmt = await self._apply_filters(stmt, **filters)

        sort_by = filters.get("sort_by", "created_at")
        sort_order = filters.get("sort_order", "desc")

        sort_attr = getattr(ProductORM, sort_by, ProductORM.created_at)
        if sort_order == "desc":
            sort_attr = sort_attr.desc()
        stmt = stmt.order_by(sort_attr).offset(skip).limit(limit)

        result = await self.session.execute(stmt)
        products = result.scalars().unique().all()
        return [_to_product_model(product) for product in products]

    async def count_products(self, **filters) -> int:
        stmt = select(func.count(ProductORM.id))
        stmt = await self._apply_filters(stmt, **filters)
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def search_products(self, keyword: str, skip: int = 0, limit: int = 20) -> List[ProductModel]:
        filters = {"search": keyword}
        return await self.get_products(skip=skip, limit=limit, **filters)

    async def count_search_results(self, keyword: str) -> int:
        return await self.count_products(search=keyword)

    async def update_stock(self, product_id: int, quantity_delta: int) -> bool:
        product = await self.session.get(ProductORM, product_id)
        if not product:
            return False

        product.stock += quantity_delta
        await self.session.commit()
        return True
