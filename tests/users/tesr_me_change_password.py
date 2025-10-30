import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_change_password_success(authenticated_client: AsyncClient):
    payload = {
        "old_password": "secret123",
        "new_password": "newsecret123"
    }
    response = await authenticated_client.patch("/users/me/change_password", json=payload)

    assert response.status_code == 200
    assert response.json()["message"] == "Пароль успешно изменен"


@pytest.mark.asyncio
async def test_change_password_wrong_old(authenticated_client: AsyncClient):
    payload = {
        "old_password": "wrongpassword",
        "new_password": "newsecret123"
    }
    response = await authenticated_client.patch("/users/me/change_password", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Неверный старый пароль"


@pytest.mark.asyncio
async def test_change_password_same_as_old(authenticated_client: AsyncClient):
    payload = {
        "old_password": "secret123",
        "new_password": "secret123"
    }
    response = await authenticated_client.patch("/users/me/change_password", json=payload)

    assert response.status_code == 400
    assert response.json()["detail"] == "Новый пароль совпадает со старым"


@pytest.mark.asyncio
async def test_change_password_unauthorized(client: AsyncClient):
    payload = {
        "old_password": "secret123",
        "new_password": "newsecret123"
    }
    response = await client.patch("/users/me/change_password", json=payload)

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_change_password_user_not_found(client: AsyncClient):
    client.app.middleware_stack = client.app.build_middleware_stack()

    @client.app.middleware("http")
    async def fake_user_not_found_middleware(request, call_next):
        request.state.user = "notfound@example.com"
        return await call_next(request)

    payload = {
        "old_password": "secret123",
        "new_password": "newsecret123"
    }
    response = await client.patch("/users/me/change_password", json=payload)
    assert response.status_code == 404
    assert response.json()["detail"] == "Пользователь не найден"


@pytest.mark.asyncio
@pytest.mark.parametrize("payload", [
    {"new_password": "short"},
    {"old_password": "secret123"},
    {}
])
async def test_change_password_invalid_data(authenticated_client: AsyncClient, payload):
    response = await authenticated_client.patch("/users/me/change_password", json=payload)
    assert response.status_code == 422
