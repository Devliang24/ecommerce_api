from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import settings


# Create async engine with MySQL connection pool configuration
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DB_ECHO if hasattr(settings, 'DB_ECHO') else settings.DEBUG,
    future=True,
    pool_size=settings.DB_POOL_SIZE if hasattr(settings, 'DB_POOL_SIZE') else 10,
    max_overflow=settings.DB_MAX_OVERFLOW if hasattr(settings, 'DB_MAX_OVERFLOW') else 20,
    pool_recycle=settings.DB_POOL_RECYCLE if hasattr(settings, 'DB_POOL_RECYCLE') else 3600,
    pool_pre_ping=settings.DB_POOL_PRE_PING if hasattr(settings, 'DB_POOL_PRE_PING') else True,
    # MySQL specific: connection arguments
    connect_args={
        "charset": "utf8mb4",
    } if "mysql" in settings.DATABASE_URL else {},
)

async_session_factory = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,
    class_=AsyncSession,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session
