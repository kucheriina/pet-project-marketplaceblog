import pytest
from src.app.api.articles import MAX_PAGE_SIZE


@pytest.mark.asyncio
async def test_get_article_first_page(client):
    response = await client.get("/articles/")
    assert response.status_code == 200
    data = response.json()
    assert data["page_number"] == 1
    assert data["page_size"] == 10
    assert "items" in data
    assert isinstance(data["items"], list)


@pytest.mark.asyncio
async def test_get_article_second_page(client):
    response = await client.get("/articles/?page_number=2&page_size=5")
    assert response.status_code == 200
    data = response.json()
    assert data["page_number"] == 2
    assert data["page_size"] == 5


@pytest.mark.asyncio
async def test_get_article_invalid_page_number(client):
    response = await client.get("/articles/?page_number=0")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_article_invalid_page_size(client):
    response = await client.get(f"/articles/?page_size={MAX_PAGE_SIZE + 1}")
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_get_article_search_match(client, test_article):
    unique_search_keyword = test_article.title

    response = await client.get(f"/articles/?search={unique_search_keyword}")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert any(unique_search_keyword in i["title"] for i in data["items"])


@pytest.mark.asyncio
async def test_get_article_filter_by_category(client, test_article):
    filtered_category = test_article.category_id

    response = await client.get(f"/articles/?category_id={filtered_category}")
    assert response.status_code == 200
    data = response.json()
    assert all(i["category_id"] == filtered_category for i in data["items"])
    assert data["total"] == 1

    response = await client.get("/articles/?category_id=2")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0


@pytest.mark.asyncio
async def test_get_article_combined_filter_search(client, test_article):
    searching_title = test_article.title
    filtered_category = test_article.category_id

    response = await client.get(f"/articles/?category_id={filtered_category}&search={searching_title}")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 1
    assert any(i["category_id"] == filtered_category and searching_title in i["title"] for i in data["items"])
