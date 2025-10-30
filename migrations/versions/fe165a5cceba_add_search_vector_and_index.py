"""add search_vector and index

Revision ID: fe165a5cceba
Revises: 6fe73deb3aa2
Create Date: 2025-06-28 00:50:20.645004

"""
from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'fe165a5cceba'
down_revision: Union[str, None] = '6fe73deb3aa2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE articles ADD COLUMN search_vector tsvector")
    op.execute("UPDATE articles SET search_vector = to_tsvector('russian', title || ' ' || content)")
    op.execute("CREATE INDEX idx_articles_search ON articles USING gin(search_vector)")
    op.execute("""
            CREATE FUNCTION articles_search_vector_update() RETURNS trigger AS $$
            begin
              new.search_vector :=
                to_tsvector('russian', new.title || ' ' || new.content);
              return new;
            end
            $$ LANGUAGE plpgsql;
        """)
    op.execute("""
            CREATE TRIGGER trigger_articles_search_vector_update
            BEFORE INSERT OR UPDATE
            ON articles
            FOR EACH ROW EXECUTE PROCEDURE articles_search_vector_update();
        """)


def downgrade() -> None:
    op.execute("DROP TRIGGER trigger_articles_search_vector_update ON articles")
    op.execute("DROP FUNCTION articles_search_vector_update()")
    op.execute("DROP INDEX idx_articles_search")
    op.execute("ALTER TABLE articles DROP COLUMN search_vector")
