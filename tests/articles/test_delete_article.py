import pytest
from sqlalchemy import select

from app.models.article import Article
from app.models.deleted_article import DeletedArticle


@pytest.mark.asyncio
async def test_delete_article_success(authenticated_client, test_article, db_session):
    response = await authenticated_client.delete(f"/articles/{test_article.id}")
    assert response.status_code == 204

    result = await db_session.execute(
        select(Article).where(Article.id == test_article.id)
    )
    article = result.scalar_one_or_none()
    assert article is None

    deleted_result = await db_session.execute(
        select(DeletedArticle).where(DeletedArticle.original_id == test_article.id)
    )
    deleted_article = deleted_result.scalar_one_or_none()
    assert deleted_article is not None


@pytest.mark.asyncio
async def test_delete_article_unauthorized(client, test_article):
    response = await client.delete(f"/articles/{test_article.id}")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_article_not_found(authenticated_client):
    response = await authenticated_client.delete("/article/0")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_article_forbidden(other_authenticated_client, test_article):
    response = await other_authenticated_client.delete(f"/articles/{test_article.id}")
    assert response.status_code == 403
