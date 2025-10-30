from sqlalchemy.ext.asyncio import async_sessionmaker as _async_sessionmaker, create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from ..core.settings import settings


DATABASE_URL = settings.database_url

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
)

AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


async_sessionmaker = _async_sessionmaker(engine, expire_on_commit=False)
