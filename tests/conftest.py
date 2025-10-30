import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from starlette.middleware import Middleware

from app.main import app
from app.db.base import Base
from app.db.database import get_session
from app.core.settings import settings
from app.models.article import Article
from app.models.user import User

settings.TESTING = True


@pytest.fixture
async def db_engine():
    engine = create_async_engine(
        settings.database_url,
        echo=False,
        future=True,
        pool_pre_ping=True,
    )
    yield engine
    await engine.dispose()


@pytest.fixture
async def db_session(db_engine):
    async_session_factory = sessionmaker(
        db_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with async_session_factory() as session:
        yield session


@pytest.fixture(autouse=True)
async def clean_db(db_session):
    for table in reversed(Base.metadata.sorted_tables):
        if table.name != "categories":
            await db_session.execute(delete(table))
    await db_session.commit()


@pytest.fixture()
async def two_users(db_session):
    user1 = User(
        email="author@example.com",
        password="secret123",
        phone_number="+70000000001",
        name="Author"
    )
    user2 = User(
        email="other@example.com",
        password="secret123",
        phone_number="+70000000002",
        name="Other User"
    )
    db_session.add_all([user1, user2])
    await db_session.commit()
    await db_session.refresh(user1)
    await db_session.refresh(user2)
    return user1, user2


def insert_fake_auth_middleware(user_email: str):
    class FakeUserMiddleware(BaseHTTPMiddleware):
        def __init__(self, app):
            super().__init__(app)
            self.user_email = user_email

        async def dispatch(self, request: Request, call_next):
            request.state.user = self.user_email
            return await call_next(request)

    app.user_middleware = [
        m for m in app.user_middleware if not isinstance(m.cls, type) or m.cls.__name__ != "FakeUserMiddleware"
    ]
    app.user_middleware.insert(0, Middleware(FakeUserMiddleware))
    app.middleware_stack = app.build_middleware_stack()


@pytest.fixture()
async def client(db_session):
    async def override_get_session():
        yield db_session

    app.dependency_overrides[get_session] = override_get_session

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest.fixture
async def admin_client(client: AsyncClient):
    insert_fake_auth_middleware("admin@admin.ru")

    payload = {
        "email": "admin@admin.ru",
        "password": "secret123",
        "phone_number": "+79999999999",
        "name": "Admin"
    }
    await client.post("/users/register", json=payload)
    await client.post("/users/login", data={"username": payload["email"], "password": payload["password"]})

    yield client

    app.user_middleware = []
    app.middleware_stack = app.build_middleware_stack()


@pytest.fixture()
async def authenticated_client(client, two_users):
    user1, _ = two_users
    insert_fake_auth_middleware(user1.email)
    yield client

    app.user_middleware = []
    app.middleware_stack = app.build_middleware_stack()


@pytest.fixture()
async def other_authenticated_client(client, two_users):
    _, user2 = two_users
    insert_fake_auth_middleware(user2.email)
    yield client

    app.user_middleware = []
    app.middleware_stack = app.build_middleware_stack()


@pytest.fixture()
async def test_article(db_session, two_users):
    user1, _ = two_users
    article = Article(
        title="Test",
        content="Test content",
        author_id=user1.id,
        category_id=1
    )
    db_session.add(article)
    await db_session.commit()
    await db_session.refresh(article)
    return article
