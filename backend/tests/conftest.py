import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from unittest.mock import AsyncMock, MagicMock

from app.core.database import Base, get_db
from app.core.redis_client import get_redis
from app.core.config import settings
from app.main import app

TEST_DB_URL = settings.DATABASE_URL.rsplit("/", 1)[0] + "/fleetly_test"

_test_engine = None


def get_test_engine():
    global _test_engine
    if _test_engine is None:
        _test_engine = create_async_engine(TEST_DB_URL, echo=False)
    return _test_engine


@pytest.fixture(scope="module", autouse=True)
async def create_tables():
    engine = get_test_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    global _test_engine
    _test_engine = None


@pytest.fixture
async def db():
    engine = get_test_engine()
    factory = async_sessionmaker(engine, expire_on_commit=False)
    async with factory() as session:
        yield session
        await session.rollback()
        for table in reversed(Base.metadata.sorted_tables):
            await session.execute(table.delete())
        await session.commit()


@pytest.fixture
def mock_redis():
    m = MagicMock()
    m.get = AsyncMock(return_value=None)
    m.setex = AsyncMock(return_value=True)
    m.delete = AsyncMock(return_value=1)
    return m


@pytest.fixture
async def client(db: AsyncSession, mock_redis):
    async def override_db():
        yield db

    async def override_redis():
        return mock_redis

    app.dependency_overrides[get_db] = override_db
    app.dependency_overrides[get_redis] = override_redis

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
        yield c

    app.dependency_overrides.clear()
