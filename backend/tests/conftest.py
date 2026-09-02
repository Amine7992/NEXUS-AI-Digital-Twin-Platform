import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from app.core.database import Base
from app.main import app

TEST_DATABASE_URL = "sqlite+aiosqlite://"


@pytest.fixture(autouse=True)
async def _isolated_database(monkeypatch):
    """Each test gets its own in-memory SQLite database (StaticPool keeps the
    single in-memory connection alive for the engine's lifetime — a fresh
    connection per checkout would otherwise see an empty database)."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    session_factory = async_sessionmaker(engine, expire_on_commit=False)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    monkeypatch.setattr("app.core.database.engine", engine)
    monkeypatch.setattr("app.core.database.async_session_factory", session_factory)

    yield

    await engine.dispose()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.fixture
async def db_session():
    """Direct DB access for tests that need to set up state the API can't
    produce yet (e.g. a non-admin user — there's no invite/role-management
    endpoint until Phase 16)."""
    import app.core.database as database_module

    async with database_module.async_session_factory() as session:
        yield session
        await session.commit()
