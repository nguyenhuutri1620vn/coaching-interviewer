"""Engine + session async của SQLAlchemy."""

from collections.abc import AsyncIterator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.config import get_settings

# pool_recycle: Neon tự tắt compute khi rảnh, nên không giữ connection quá lâu.
engine = create_async_engine(get_settings().database_url, pool_pre_ping=True, pool_recycle=300)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_db() -> AsyncIterator[AsyncSession]:
    """Dependency của FastAPI: mỗi request một session, tự đóng khi xong."""
    async with SessionLocal() as session:
        yield session
