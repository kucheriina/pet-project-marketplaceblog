import pytest


@pytest.mark.asyncio
async def test_login_success(client):
    payload = {
        "email": "test@test.com",
        "password": "secret123",
        "phone_number": "+79645461123",
        "name": "Test user"
    }

    await client.post("/users/register", json=payload)
    response = await client.post("/users/login", data={"username": "test@test.com", "password": "secret123"})

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful"


@pytest.mark.asyncio
@pytest.mark.parametrize("data", [
    ({"username": "wrongemail@test.ru", "password": "secret123"}),
    ({"username": "test@test.com", "password": "wrongPassword"})
])
async def test_login_wrong_credentials(client, data):
    payload = {
        "email": "test@test.com",
        "password": "secret123",
        "phone_number": "+79645461123",
        "name": "Test user"
    }

    await client.post("/users/register", json=payload)
    response = await client.post("/users/login", data=data)

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid credentials"
