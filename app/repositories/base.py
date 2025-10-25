from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.session import async_session_factory


class BaseRepository:
    session_factory: async_sessionmaker = async_session_factory

    def __init__(self, session_factory: async_sessionmaker | None = None):
        if session_factory is not None:
            self.session_factory = session_factory
