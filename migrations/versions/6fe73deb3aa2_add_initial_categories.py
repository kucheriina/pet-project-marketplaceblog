"""add initial categories

Revision ID: 6fe73deb3aa2
Revises: 648a3650b816
Create Date: 2025-06-26 10:00:53.748068

"""
from typing import Sequence, Union
from alembic import op
from sqlalchemy.sql import table, column
from sqlalchemy import String


# revision identifiers, used by Alembic.
revision: str = '6fe73deb3aa2'
down_revision: Union[str, None] = '648a3650b816'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


category_table = table(
    'categories',
    column('name', String)
)


def upgrade():
    op.bulk_insert(category_table, [
        {"name": "Животные"},
        {"name": "Растения"},
        {"name": "Одежда"},
        {"name": "Еда"},
        {"name": "Музыка"},
        {"name": "Техника"},
    ])


def downgrade():
    op.execute(
        "DELETE FROM categories WHERE name IN ('Животные', 'Растения', 'Одежда', 'Еда', 'Музыка', 'Техника')"
    )
