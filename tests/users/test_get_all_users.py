import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_all_users_as_admin(admin_client: AsyncClient):
    users = [
        {
            "email": "user1@example.com",
            "password": "secret123",
            "phone_number": "+71111111111",
            "name": "User One"
        },
        {
            "email": "user2@example.com",
            "password": "secret123",
            "phone_number": "+72222222222",
            "name": "User Two"
        }
    ]

    for user in users:
        response = await admin_client.post("/users/register", json=user)
        assert response.status_code == 201

    response = await admin_client.get("/users/")
    assert response.status_code == 200
    data = response.json()

    assert isinstance(data, list)
    emails = [u["email"] for u in data]
    assert "admin@admin.ru" in emails
    assert "user1@example.com" in emails
    assert "user2@example.com" in emails


@pytest.mark.asyncio
async def test_get_all_users_unauthorized(client: AsyncClient):
    response = await client.get("/users/")
    assert response.status_code == 403
    assert response.json()["detail"] == "Недостаточно прав"


@pytest.mark.asyncio
async def test_get_all_users_pagination(admin_client: AsyncClient):
    for i in range(25):
        user = {
            "email": f"u{i}@example.com",
            "password": "secret123",
            "phone_number": f"+79000000{i:03d}",
            "name": "Test user"
        }
        response = await admin_client.post("/users/register", json=user)
        assert response.status_code == 201, response.text

    response = await admin_client.get("/users/?page=2")
    assert response.status_code == 200
    data = response.json()

    assert isinstance(data, list)
    assert len(data) <= 20
    assert len(data) > 0
