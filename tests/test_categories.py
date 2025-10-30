import pytest
from sqlalchemy import select
from src.app.models.category import Category


@pytest.mark.asyncio
async def test_create_category_success(admin_client, db_session):
    payload = {"name": "Test Category Success"}
    response = await admin_client.post("/categories/create", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == payload["name"]

    result = await db_session.execute(select(Category).where(Category.name == payload["name"]))
    category = result.scalar_one_or_none()
    assert category is not None


@pytest.mark.asyncio
async def test_create_category_duplicate(admin_client, db_session):
    db_session.add(Category(name="Test duplicate"))
    await db_session.commit()

    payload = {"name": "Test duplicate"}
    response = await admin_client.post("/categories/create", json=payload)
    assert response.status_code == 400
    assert response.json()["detail"] == "Категория с таким названием уже существует"


@pytest.mark.asyncio
async def test_create_category_unauthorized(client):
    payload = {"name": "New Category"}
    response = await client.post("/categories/create", json=payload)
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_get_categories(client, db_session):
    db_session.add_all([
        Category(name="Category 1"),
        Category(name="Category 2")
    ])
    await db_session.commit()

    response = await client.get("/categories/")
    assert response.status_code == 200
    data = response.json()
    names = [c["name"] for c in data]
    assert "Category 1" in names
    assert "Category 2" in names
