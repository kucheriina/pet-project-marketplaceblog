import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_get_user_by_id_success(admin_client: AsyncClient):
    new_user = {
        "email": "random@example.com",
        "password": "random123",
        "phone_number": "+70001112233",
        "name": "Random User"
    }
    response = await admin_client.post("/users/register", json=new_user)
    assert response.status_code == 201
    created_user_id = response.json()["id"]

    response = await admin_client.get(f"/users/{created_user_id}")
    assert response.status_code == 200
    assert response.json()["email"] == new_user["email"]


@pytest.mark.asyncio
async def test_get_user_by_id_non_existent(admin_client: AsyncClient):
    response = await admin_client.get(f"/users/{0}")
    assert response.status_code == 404
    assert response.json()["detail"] == "Пользователь не найден"
