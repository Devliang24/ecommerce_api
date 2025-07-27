from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings


class Base(DeclarativeBase):
    pass


# Only create engine and session factory if not in mock mode
if not settings.USE_MOCK_DB:
    # Create async engine
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=settings.DEBUG,
        pool_pre_ping=True,
        pool_recycle=300,
    )
    
    # Create async session factory
    async_session_factory = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
else:
    # Mock mode - set to None
    engine = None
    async_session_factory = None


async def get_db() -> AsyncSession:
    """Dependency to get database session"""
    if settings.USE_MOCK_DB:
        # Should not be called in mock mode
        raise RuntimeError("get_db should not be called in mock mode. Use app.core.deps_loader.get_db instead.")
    
    async with async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_tables():
    """Create all tables"""
    if settings.USE_MOCK_DB:
        # No tables to create in mock mode
        return
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)