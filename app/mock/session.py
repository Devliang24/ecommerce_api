"""Mock database session for lightweight deployment"""
from app.mock.database import get_mock_db, MockSession
from typing import AsyncGenerator


async def get_db() -> AsyncGenerator[MockSession, None]:
    """Get mock database session"""
    async with get_mock_db() as session:
        yield session