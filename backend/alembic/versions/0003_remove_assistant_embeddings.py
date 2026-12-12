"""Remove generated assistant embeddings.

Revision ID: 0003_remove_assistant_embeddings
Revises: 0002_sample_data
"""

import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

from alembic import op

revision = "0003_remove_assistant_embeddings"
down_revision = "0002_sample_data"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.drop_table("embedding_chunk")


def downgrade() -> None:
    op.create_table(
        "embedding_chunk",
        sa.Column("id", sa.BigInteger(), primary_key=True, autoincrement=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("source", sa.String(255), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
    )
    op.execute(
        "CREATE INDEX idx_embedding_chunk_hnsw "
        "ON embedding_chunk USING hnsw (embedding vector_cosine_ops)"
    )
