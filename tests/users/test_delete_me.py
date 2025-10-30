import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_delete_user_success(authenticated_client: AsyncClient):
    response = await authenticated_client.delete("/users/me")
    assert response.status_code == 200
    assert response.json()["message"] == "Пользователь успешно удален"

    response = await authenticated_client.get("/users/me")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_user_unauthorized_or_not_found(client: AsyncClient):
    response = await client.delete("/users/me")
    assert response.status_code == 401
