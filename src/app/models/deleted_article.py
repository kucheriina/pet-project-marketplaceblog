from sqlalchemy import Column, Integer, String, Text, DateTime, func
from ..db.base import Base


class DeletedArticle(Base):
    __tablename__ = "deleted_articles"

    id = Column(Integer, primary_key=True, index=True)
    original_id = Column(Integer, nullable=False)

    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    preview_url = Column(String(255), nullable=True)

    created_at = Column(DateTime(timezone=True), nullable=False)
    updated_at = Column(DateTime(timezone=True), nullable=False)

    author_id = Column(Integer, nullable=True)
    category_id = Column(Integer, nullable=True)

    deleted_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
