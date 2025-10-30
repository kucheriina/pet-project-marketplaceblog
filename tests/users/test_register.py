import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_user_success(client: AsyncClient):
    response = await client.post("/users/register", json={
        "email": "test@example.com",
        "password": "password123",
        "phone_number": "123456700",
        "name": "Test User"
    })

    print(response.status_code)
    print(response.json())

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"


@pytest.mark.asyncio
@pytest.mark.parametrize("payload, missing_field", [
    ({"password": "password123", "phone_number": "123456700", "name": "Test"}, "email"),
    ({"email": "test2@example.com", "phone_number": "123456700", "name": "Test"}, "password"),
    ({"email": "test3@example.com", "password": "password123", "name": "Test"}, "phone_number"),
    ({"email": "test3@example.com", "password": "password123", "phone_number": "123456700"}, "name")
])
async def test_register_user_missing_fields(client: AsyncClient, payload, missing_field):
    response = await client.post("/users/register", json=payload)
    assert response.status_code == 422
    assert missing_field in response.text


@pytest.mark.parametrize("payload, expected_type, field", [
    (
        {"email": "invalid-email", "password": "password123", "phone_number": "1234567890", "name": "Name"},
        "value_error", "email"
    ),
    (
        {"email": "test1@example.com", "password": "123", "phone_number": "1234567890", "name": "Name"},
        "string_too_short", "password"
    ),
    (
        {"email": "test2@example.com", "password": "password123", "phone_number": "ab23232cdef", "name": "Name"},
        "string_pattern_mismatch", "phone_number"
    ),
    (
        {"email": "test3@example.com", "password": "password123", "phone_number": "1234567890", "name": "123"},
        "string_pattern_mismatch", "name"
    ),
])
@pytest.mark.asyncio
async def test_register_user_invalid_fields(client: AsyncClient, payload, expected_type, field):
    response = await client.post("/users/register", json=payload)

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(
        error["loc"] == ["body", field] and expected_type in error["type"]
        for error in errors
    )


@pytest.mark.asyncio
async def test_register_user_duplicate_email(client: AsyncClient):
    payload = {
        "email": "duplicate@example.com",
        "password": "password123",
        "phone_number": "+71234567890",
        "name": "User"
    }

    response1 = await client.post("/users/register", json=payload)
    assert response1.status_code == 201

    response2 = await client.post("/users/register", json=payload)
    assert response2.status_code == 400
    assert response2.json()["detail"] == "Email уже зарегистрирован"


@pytest.mark.asyncio
async def test_register_user_duplicate_phone(client: AsyncClient):
    first_user = {
        "email": "unique@example.com",
        "password": "password123",
        "phone_number": "+71234567890",
        "name": "User"
    }
    response1 = await client.post("/users/register", json=first_user)
    assert response1.status_code == 201

    second_user = {
        "email": "other@example.com",
        "password": "password123",
        "phone_number": "+71234567890",
        "name": "OtherUser"
    }
    response2 = await client.post("/users/register", json=second_user)
    assert response2.status_code == 400
    assert response2.json()["detail"] == "Пользователь с таким номером уже зарегистрирован"
