from pydantic import BaseModel, HttpUrl, ConfigDict, Field
from datetime import datetime
from typing import Optional, List


class ArticleCreate(BaseModel):
    title: str = Field(..., max_length=255)
    content: str
    category_id: int


class ArticleRead(BaseModel):
    id: int
    title: str
    content: str
    category_id: int
    preview_url: Optional[HttpUrl]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ArticlePagination(BaseModel):
    total: int
    page_number: int
    page_size: int
    items: List[ArticleRead]
