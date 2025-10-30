import pytest
from httpx import AsyncClient


@pytest.mark.parametrize("update_data", [
    {"email": "updated@example.com"},
    {"phone_number": "+79998887766"},
    {"name": "New Name"}
])
@pytest.mark.asyncio
async def test_update_single_field(authenticated_client: AsyncClient, update_data):
    response = await authenticated_client.patch("/users/me", json=update_data)
    assert response.status_code == 200
    response_data = response.json()
    for key, value in update_data.items():
        assert response_data[key] == value


@pytest.mark.asyncio
async def test_updated_all_field(authenticated_client: AsyncClient):
    update_data = {
        "email": "allfields@example.com",
        "phone_number": "+79990001122",
        "name": "Updated Name"
    }
    response = await authenticated_client.patch("/users/me", json=update_data)
    assert response.status_code == 200
    for key, value in update_data.items():
        assert response.json()[key] == value


@pytest.mark.asyncio
@pytest.mark.parametrize("conflict_field, conflict_value, expected_message", [
    ("email", "existing@example.ru", "Email уже зарегистрирован"),
    ("phone_number", "+70000000000", "Номер уже зарегистирован"),
])
async def test_update_duplicate(authenticated_client: AsyncClient, client: AsyncClient, conflict_field, conflict_value, expected_message):
    await client.post("/users/register", json={
        "email": "existing@example.ru",
        "password": "secret123",
        "phone_number": "+70000000000",
        "name": "Conflict User"
    })

    response = await authenticated_client.patch("/users/me", json={conflict_field: conflict_value})
    assert response.status_code == 400
    assert response.json()["detail"] == expected_message


@pytest.mark.asyncio
async def test_update_unauthorized(client: AsyncClient):
    response = await client.patch("/users/me", json={"name": "Should Fail"})
    assert response.status_code == 401


@pytest.mark.parametrize("invalid_data", [
    {"email": "bad-email"},
    {"phone_number": "notaphone"},
    {"name": "1"},
])
@pytest.mark.asyncio
async def test_update_invalid_data(authenticated_client: AsyncClient, invalid_data):
    response = await authenticated_client.patch("/users/me", json=invalid_data)
    assert response.status_code == 422
