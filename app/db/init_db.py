from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.db.models import Category, Product, User


@dataclass
class SeedUser:
    username: str
    email: str
    password: str
    role: str
    full_name: str
    shipping_address: str


@dataclass
class SeedCategory:
    name: str
    description: str


@dataclass
class SeedProduct:
    name: str
    description: str
    price: float
    stock: int
    category_name: str


async def seed_database(session: AsyncSession) -> None:
    existing = await session.execute(select(User).limit(1))
    if existing.scalars().first():
        return

    seed_users = [
        SeedUser(
            username="admin",
            email="admin@example.com",
            password="admin123",
            role="admin",
            full_name="System Administrator",
            shipping_address="123 Admin Street, Admin City, 12345",
        ),
        SeedUser(
            username="demo",
            email="demo@example.com",
            password="demo123",
            role="user",
            full_name="Demo User",
            shipping_address="456 Demo Lane, Demo Town, 67890",
        ),
    ]

    seed_categories = [
        SeedCategory(name="Electronics", description="Electronic devices and gadgets"),
        SeedCategory(name="Books", description="Books and publications"),
    ]

    seed_products = [
        SeedProduct(
            name="iPhone 15",
            description="Latest Apple smartphone",
            price=999.99,
            stock=50,
            category_name="Electronics",
        ),
        SeedProduct(
            name="Python Programming",
            description="Learn Python programming",
            price=49.99,
            stock=100,
            category_name="Books",
        ),
        SeedProduct(
            name="MacBook Pro",
            description="Professional laptop computer",
            price=1999.99,
            stock=25,
            category_name="Electronics",
        ),
        SeedProduct(
            name="JavaScript Guide",
            description="Complete JavaScript programming guide",
            price=39.99,
            stock=75,
            category_name="Books",
        ),
    ]

    categories = {}
    for cat in seed_categories:
        category = Category(name=cat.name, description=cat.description)
        session.add(category)
        categories[cat.name] = category

    await session.flush()

    for prod in seed_products:
        category = categories.get(prod.category_name)
        session.add(
            Product(
                name=prod.name,
                description=prod.description,
                price=prod.price,
                stock=prod.stock,
                category=category,
            )
        )

    for usr in seed_users:
        session.add(
            User(
                username=usr.username,
                email=usr.email,
                hashed_password=get_password_hash(usr.password),
                role=usr.role,
                full_name=usr.full_name,
                shipping_address=usr.shipping_address,
            )
        )

    await session.commit()
