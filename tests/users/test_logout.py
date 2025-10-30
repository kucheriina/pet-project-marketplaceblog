import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_logout_success(authenticated_client: AsyncClient):
    response = await authenticated_client.post("/users/logout")
    assert response.status_code == 200
    assert response.json()["message"] == "Logged out successfully"

    set_cookie = response.headers.get("set-cookie", "")
    assert "access_token=" in set_cookie and "Max-Age=0" in set_cookie


@pytest.mark.asyncio
async def test_logout_without_auth(client: AsyncClient):
    response = await client.post("/users/logout")
    assert response.status_code == 200
    assert response.json()["message"] == "Logged out successfully"

    set_cookie = response.headers.get("set-cookie", "")
    assert "access_token=" in set_cookie and "Max-Age=0" in set_cookie
