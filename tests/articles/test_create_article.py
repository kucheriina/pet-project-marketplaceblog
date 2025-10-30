import io
import pytest


@pytest.mark.asyncio
async def test_create_article_success(authenticated_client):
    response = await authenticated_client.post(
        "/articles/create",
        data={
            "title": "Test Article",
            "content": "Some content",
            "category_id": "1"
        },
        files={
            "preview_url": ("image.png", io.BytesIO(b"testimage"), "image/png")
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Article"
    assert data["content"] == "Some content"
    assert "preview_url" in data


@pytest.mark.asynco
async def test_create_article_unauthorized(client):
    response = await client.post(
        "/articles/create",
        data={
            "title": "Test title",
            "content": "Content",
            "category_id": "1"
        },
        files={
            "preview_url": ("image.png", io.BytesIO(b"data"), "image/png")
        }
    )

    assert response.status_code == 401


@pytest.mark.asynco
async def test_create_article_invalid_category(authenticated_client):
    response = await authenticated_client.post(
        "/article/create",
        data={
            "title": "Test Article",
            "content": "Some content",
            "category_id": "9999999",
        },
        files={
            "preview_url": ("image.png", io.BytesIO(b"data"), "image/png")
        }
    )
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_create_article_no_fields(authenticated_client):
    response = await authenticated_client.post("/articles/create")
    print(response.json())
    assert response.status_code == 422


@pytest.mark.asyncio
@pytest.mark.parametrize("missing_filed", ["title", "content", "category_id", "preview_url"])
async def test_article_missing_field(authenticated_client, missing_filed):
    data = {
        "title": "Test",
        "content": "Test",
        "category_id": "1",
    }
    files = {
        "preview_url": ("image.png", io.BytesIO(b"test"), "image/png")
    }

    if missing_filed in data:
        del data[missing_filed]
    if missing_filed == "preview_url":
        files = {}

    response = await authenticated_client.post("/articles/create", data=data, files=files)
    assert response.status_code == 422
