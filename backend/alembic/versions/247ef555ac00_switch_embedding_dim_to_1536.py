"""switch embedding dim to 1536

Revision ID: 247ef555ac00
Revises: d8a91c4e2b01
Create Date: 2026-04-22 23:17:33.311929

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import sqlmodel
from sqlalchemy.dialects import postgresql

revision: str = '247ef555ac00'
down_revision: Union[str, None] = 'd8a91c4e2b01'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _swap_vector_column(table: str, column: str, index: str, dim: int) -> None:
    op.execute(f"DROP INDEX IF EXISTS {index}")
    
    # We use a raw execute to alter column type because pgvector requires it for dim changes
    op.execute(f"ALTER TABLE {table} ALTER COLUMN {column} TYPE vector({dim})")
    
    op.execute(
        f"CREATE INDEX {index} ON {table} "
        f"USING ivfflat ({column} vector_cosine_ops) WITH (lists = 100)"
    )

def upgrade() -> None:
    _swap_vector_column("news_items", "embedding", "ix_news_items_embedding", 1536)
    _swap_vector_column(
        "story_log",
        "rendered_title_embedding",
        "ix_story_log_rendered_embedding",
        1536,
    )


def downgrade() -> None:
    _swap_vector_column("news_items", "embedding", "ix_news_items_embedding", 768)
    _swap_vector_column(
        "story_log",
        "rendered_title_embedding",
        "ix_story_log_rendered_embedding",
        768,
    )
