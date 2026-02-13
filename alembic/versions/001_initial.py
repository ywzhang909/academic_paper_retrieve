"""Initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create papers table
    op.create_table(
        'papers',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid4),
        sa.Column('title', sa.Text(), nullable=True),
        sa.Column('abstract', sa.Text(), nullable=True),
        sa.Column('doi', sa.String(255), unique=True, index=True, nullable=True),
        sa.Column('arxiv_id', sa.String(100), unique=True, index=True, nullable=True),
        sa.Column('pmid', sa.String(50), unique=True, index=True, nullable=True),
        sa.Column('authors', postgresql.JSON(), nullable=True),
        sa.Column('year', sa.Integer(), nullable=True),
        sa.Column('venue', sa.String(500), nullable=True),
        sa.Column('volume', sa.String(50), nullable=True),
        sa.Column('issue', sa.String(50), nullable=True),
        sa.Column('pages', sa.String(100), nullable=True),
        sa.Column('pdf_url', sa.String(1000), nullable=True),
        sa.Column('source_url', sa.String(1000), nullable=True),
        sa.Column('file_path', sa.String(1000), nullable=True),
        sa.Column('file_hash', sa.String(64), index=True, nullable=True),
        sa.Column('status', sa.String(50), index=True, default='pending'),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('full_text', sa.Text(), nullable=True),
        sa.Column('keywords', postgresql.JSON(), nullable=True),
        sa.Column('references', postgresql.JSON(), nullable=True),
        sa.Column('citations', postgresql.JSON(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create tags table
    op.create_table(
        'tags',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid4),
        sa.Column('name', sa.String(100), unique=True, index=True),
        sa.Column('color', sa.String(7), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
    )

    # Create collections table
    op.create_table(
        'collections',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, default=uuid4),
        sa.Column('name', sa.String(255)),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('parent_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('collections.id'), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )

    # Create paper_tags association table
    op.create_table(
        'paper_tags',
        sa.Column('paper_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('papers.id'), primary_key=True),
        sa.Column('tag_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('tags.id'), primary_key=True),
    )

    # Create collection_papers association table
    op.create_table(
        'collection_papers',
        sa.Column('collection_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('collections.id'), primary_key=True),
        sa.Column('paper_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('papers.id'), primary_key=True),
        sa.Column('added_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('notes', sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table('collection_papers')
    op.drop_table('paper_tags')
    op.drop_table('collections')
    op.drop_table('tags')
    op.drop_table('papers')
