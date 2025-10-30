import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_me_success(authenticated_client):
    response = await authenticated_client.get("/users/me")
    assert response.status_code == 200
    assert "email" in response.json()


@pytest.mark.asyncio
async def test_get_me_unauthorized(client: AsyncClient):
    response = await client.get("/users/me")
    assert response.status_code == 401
    assert response.json()["detail"] == "Unauthorized"
