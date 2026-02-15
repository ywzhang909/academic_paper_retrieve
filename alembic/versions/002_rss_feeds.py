"""Add RSS feed tables

Revision ID: 002
Revises: 001
Create Date: 2024-01-15 00:00:00.000000

"""
from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create rss_feeds table
    op.create_table(
        'rss_feeds',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid4),
        sa.Column('name', sa.String(255)),
        sa.Column('url', sa.String(1000), unique=True, index=True),
        sa.Column('feed_type', sa.String(50), default='journal'),
        sa.Column('venue', sa.String(500), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('last_fetched_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('fetch_interval_minutes', sa.Integer(), default=60),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create rss_entries table
    op.create_table(
        'rss_entries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid4),
        sa.Column('feed_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('rss_feeds.id'), index=True),
        sa.Column('guid', sa.String(1000), nullable=True, index=True),
        sa.Column('title', sa.Text()),
        sa.Column('link', sa.String(1000), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('author', sa.String(500), nullable=True),
        sa.Column('published', sa.DateTime(timezone=True), nullable=True),
        sa.Column('updated', sa.DateTime(timezone=True), nullable=True),
        sa.Column('doi', sa.String(255), nullable=True, index=True),
        sa.Column('arxiv_id', sa.String(100), nullable=True, index=True),
        sa.Column('is_read', sa.Boolean(), default=False),
        sa.Column('is_saved', sa.Boolean(), default=False),
        sa.Column('paper_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('papers.id'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table('rss_entries')
    op.drop_table('rss_feeds')
