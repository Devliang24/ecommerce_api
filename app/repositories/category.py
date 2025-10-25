from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Category as CategoryORM
from app.models.category import Category as CategoryModel


def _to_category_model(category: CategoryORM) -> CategoryModel:
    return CategoryModel(
        id=category.id,
        name=category.name,
        description=category.description,
        created_at=category.created_at,
        updated_at=category.updated_at,
    )


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, category_id: int) -> Optional[CategoryModel]:
        category = await self.session.get(CategoryORM, category_id)
        return _to_category_model(category) if category else None

    async def get_by_name(self, name: str) -> Optional[CategoryModel]:
        result = await self.session.execute(select(CategoryORM).where(CategoryORM.name == name))
        category = result.scalars().first()
        return _to_category_model(category) if category else None

    async def create_category(self, category_data: dict) -> CategoryModel:
        db_category = CategoryORM(**category_data)
        self.session.add(db_category)
        await self.session.commit()
        await self.session.refresh(db_category)
        return _to_category_model(db_category)

    async def update_category(self, category: CategoryModel, update_data: dict) -> CategoryModel:
        db_category = await self.session.get(CategoryORM, category.id)
        if not db_category:
            return category

        for key, value in update_data.items():
            setattr(db_category, key, value)

        await self.session.commit()
        await self.session.refresh(db_category)
        return _to_category_model(db_category)

    async def delete_category(self, category_id: int) -> bool:
        category = await self.session.get(CategoryORM, category_id)
        if not category:
            return False

        await self.session.delete(category)
        await self.session.commit()
        return True

    async def get_categories(self, skip: int = 0, limit: int = 20) -> List[CategoryModel]:
        result = await self.session.execute(
            select(CategoryORM).order_by(CategoryORM.name).offset(skip).limit(limit)
        )
        return [_to_category_model(cat) for cat in result.scalars().all()]

    async def count_categories(self) -> int:
        result = await self.session.execute(select(CategoryORM))
        return len(result.scalars().all())

    async def get_all_categories(self) -> List[CategoryModel]:
        result = await self.session.execute(select(CategoryORM).order_by(CategoryORM.name))
        return [_to_category_model(cat) for cat in result.scalars().all()]
