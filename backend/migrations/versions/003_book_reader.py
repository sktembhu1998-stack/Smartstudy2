"""Add book reader pdf_url, video_position, and file_data to notes

Revision ID: 003_book_reader
Revises: 002_add_video_url
Create Date: 2026-12-11
"""
from alembic import op
import sqlalchemy as sa

revision = "003_book_reader"
down_revision = "002_add_video_url"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("notes", sa.Column("pdf_url", sa.String(500), nullable=True))
    op.add_column("notes", sa.Column("video_position", sa.String(20), nullable=False, server_default="top"))
    op.add_column("notes", sa.Column("file_data", sa.LargeBinary(), nullable=True))


def downgrade():
    op.drop_column("notes", "file_data")
    op.drop_column("notes", "video_position")
    op.drop_column("notes", "pdf_url")
