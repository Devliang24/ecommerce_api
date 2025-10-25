from __future__ import annotations

from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.db.models import User as UserORM
from app.models.user import User as UserModel


def _to_user_model(user: UserORM) -> UserModel:
    return UserModel(
        id=user.id,
        username=user.username,
        email=user.email,
        hashed_password=user.hashed_password,
        role=user.role,
        full_name=user.full_name,
        shipping_address=user.shipping_address,
        is_active=user.is_active,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, user_id: int) -> Optional[UserModel]:
        user = await self.session.get(UserORM, user_id)
        return _to_user_model(user) if user else None

    async def get_by_username(self, username: str) -> Optional[UserModel]:
        result = await self.session.execute(select(UserORM).where(UserORM.username == username))
        user = result.scalars().first()
        return _to_user_model(user) if user else None

    async def get_by_email(self, email: str) -> Optional[UserModel]:
        result = await self.session.execute(select(UserORM).where(UserORM.email == email))
        user = result.scalars().first()
        return _to_user_model(user) if user else None

    async def create_user(self, user_data: dict) -> UserModel:
        data = user_data.copy()
        password = data.pop("password", None)
        if password:
            data["hashed_password"] = get_password_hash(password)

        db_user = UserORM(**data)
        self.session.add(db_user)
        await self.session.commit()
        await self.session.refresh(db_user)
        return _to_user_model(db_user)

    async def update_user(self, user: UserModel, update_data: dict) -> UserModel:
        db_user = await self.session.get(UserORM, user.id)
        if not db_user:
            return user

        for key, value in update_data.items():
            if key == "password":
                db_user.hashed_password = get_password_hash(value)
            else:
                setattr(db_user, key, value)

        await self.session.commit()
        await self.session.refresh(db_user)
        return _to_user_model(db_user)
