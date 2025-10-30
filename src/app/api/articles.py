import datetime
from typing import Optional
from fastapi import APIRouter, status, Form, UploadFile, File, Depends, HTTPException, Request, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from uuid import uuid4
from minio.error import S3Error
import io

from ..schemas.arcticle import ArticleCreate, ArticleRead, ArticlePagination
from ..db.database import get_session
from ..core.minio_client import minio_client, ensure_minio_bucket
from ..models.article import Article
from ..models.category import Category
from ..models.user import User
from ..models.deleted_article import DeletedArticle
from ..core.settings import settings

MAX_PAGE_SIZE = 20
router = APIRouter(prefix="/articles", tags=["Articles"])


@router.post(
    "/create",
    response_model=ArticleRead,
    status_code=status.HTTP_201_CREATED
)
async def create_article(
        request: Request,
        title: str = Form(...),
        content: str = Form(...),
        category_id: int = Form(...),
        preview_url: UploadFile = File(...),
        db: AsyncSession = Depends(get_session)
):
    article_data = ArticleCreate(
        title=title,
        content=content,
        category_id=category_id
    )

    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    category_result = await db.execute(select(Category).where(Category.id == category_id))
    category = category_result.scalar_one_or_none()
    if not category:
        raise HTTPException(status_code=404, detail="Категория не найдена")

    ext = preview_url.filename.rsplit('.', 1)[-1] if '.' in preview_url.filename else ''
    if not ext:
        raise HTTPException(status_code=400, detail="Файл должен иметь расширение")
    filename = f"{uuid4()}.{ext}"

    try:
        ensure_minio_bucket("images")
        image_content = await preview_url.read()
        file_stream = io.BytesIO(image_content)
        minio_client.put_object(
            bucket_name="images",
            object_name=filename,
            data=file_stream,
            length=len(image_content),
            content_type=preview_url.content_type
        )
    except S3Error as e:
        print(f"Ошибка загрузки изображения: {e}")
        raise HTTPException(status_code=500, detail="Ошибка загрузки изображения")

    new_article = Article(
        title=article_data.title,
        content=article_data.content,
        category_id=article_data.category_id,
        preview_url=f"{settings.minio_url}/images/{filename}",
        author_id=user.id
    )
    try:
        db.add(new_article)
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Не удалось создать статью")

    await db.refresh(new_article)

    return new_article


@router.get("/", response_model=ArticlePagination)
async def get_all_articles(
        page_number: int = Query(1, ge=1),
        page_size: int = Query(10, ge=1, le=MAX_PAGE_SIZE),
        search: Optional[str] = Query(None),
        category_id: Optional[int] = Query(None),
        db: AsyncSession = Depends(get_session)):

    offset = (page_number - 1) * MAX_PAGE_SIZE

    query = select(Article)
    count_query = select(func.count(Article.id))
    filters = []

    if category_id is not None:
        filters.append(Article.category_id == category_id)

    if search:
        search_query = func.plainto_tsquery('russian', search)
        filters.append(Article.search_vector.op('@@')(search_query))

    if filters:
        query = query.where(and_(*filters))
        count_query = count_query.where(and_(*filters))

    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    query = (
        query
        .order_by(Article.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )

    result = await db.execute(query)
    articles = result.scalars().all()
    return ArticlePagination(
        total=total,
        page_number=page_number,
        page_size=page_size,
        items=articles
    )


@router.patch("/{article_id}", response_model=ArticleRead, status_code=status.HTTP_200_OK)
async def edit_article(
        article_id: int,
        request: Request,
        title: Optional[str] = Form(None, max_length=255),
        content: Optional[str] = Form(None),
        category_id: Optional[int] = Form(None),
        preview_url: Optional[UploadFile] = File(None),
        db: AsyncSession = Depends(get_session)
):
    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    article_result = await db.execute(
        select(Article).where(Article.id == article_id)
    )
    article = article_result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    if article.author_id != user.id:
        raise HTTPException(status_code=403, detail="Нет прав на редактирование этой статьи")

    if category_id is not None:
        category_result = await db.execute(select(Category).where(Category.id == category_id))
        category = category_result.scalar_one_or_none()
        if not category:
            raise HTTPException(status_code=400, detail="Категории с таким id не существует")
        article.category_id = category_id

    if title is not None:
        article.title = title
    if content is not None:
        article.content = content

    if preview_url:
        if '.' in preview_url.filename:
            ext = preview_url.filename.rsplit('.', 1)[-1]
        else:
            raise HTTPException(status_code=400, detail="Файл должен иметь расширение")

        filename = f"{uuid4()}.{ext}"

        try:
            ensure_minio_bucket("images")
            image_content = await preview_url.read()
            file_stream = io.BytesIO(image_content)
            minio_client.put_object(
                bucket_name="images",
                object_name=filename,
                data=file_stream,
                length=len(image_content),
                content_type=preview_url.content_type or "application/octet-stream"
            )
        except S3Error as e:
            print(f"Ошибка загрузки файла в Minio: {e}")
            raise

        article.preview_url = f"{settings.minio_url}/images/{filename}"

    try:
        await db.commit()
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=500, detail="Не удалось изменить статью")

    await db.refresh(article)

    return article


@router.delete("/{article_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_article(
        article_id: int,
        request: Request,
        db: AsyncSession = Depends(get_session)
):
    email = getattr(request.state, "user", None)
    if not email:
        raise HTTPException(status_code=401, detail="Unauthorized")

    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")

    article_result = await db.execute(
        select(Article).where(Article.id == article_id)
    )
    article = article_result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    if article.author_id != user.id:
        raise HTTPException(status_code=403, detail="Нет прав на удаление этой статьи")

    deleted_article = DeletedArticle(
        original_id=article.id,
        title=article.title,
        content=article.content,
        preview_url=article.preview_url,
        created_at=article.created_at,
        updated_at=article.updated_at,
        author_id=article.author_id,
        category_id=article.category_id,
        deleted_at=datetime.datetime.now(datetime.UTC)
    )

    try:
        db.add(deleted_article)
        await db.delete(article)
        await db.commit()
    except Exception as e:
        await db.rollback()
        print("ERROR during delete:", repr(e))
        raise HTTPException(status_code=500, detail="Не удалось удалить статью")

    return None
