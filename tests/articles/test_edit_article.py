import io
import pytest
from app.main import app


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "update_data",
    [
        {"title": "Updated Title"},
        {"content": "Updated Content"},
        {"category_id": 1},
    ]
)
async def test_update_article_partial(authenticated_client, test_article, update_data):
    response = await authenticated_client.patch(
        f"articles/{test_article.id}",
        data={k: str(v) for k, v in update_data.items()}
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_update_article_all_fields(authenticated_client, test_article):
    response = await authenticated_client.patch(
        f"/articles/{test_article.id}",
        data={
            "title": "All updated",
            "content": "All content updated",
            "category_id": "1"
        },
        files={
            "preview_url": ("image.png", io.BytesIO(b"new"), "image/png")
        }
    )
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_update_article_unauthorized(client, test_article):
    app.user_middleware = []
    app.middleware_stack = app.build_middleware_stack()

    response = await client.patch(f"/articles/{test_article.id}", data={"title": "unauthorized user"})
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_update_article_not_found(authenticated_client):
    response = await authenticated_client.patch("/articles/0", data={"title": "non existing article"})
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_article_forbidden(other_authenticated_client, test_article):
    response = await other_authenticated_client.patch(f"/articles/{test_article.id}", data={"title": "don't have permission"})
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_update_article_invalid_category(authenticated_client, test_article):
    response = await authenticated_client.patch(f"/articles/{test_article.id}", data={"category_id": "0"})
    assert response.status_code == 400


@pytest.mark.asyncio
@pytest.mark.parametrize("data", [
    {"title": ""},
    {"content": ""},
    {"title": "", "content": ""}
])
async def test_update_article_empty_fields(authenticated_client, test_article, data):
    response = await authenticated_client.patch(f"/article/{test_article.id}", data=data)
    assert response.status_code == 404
