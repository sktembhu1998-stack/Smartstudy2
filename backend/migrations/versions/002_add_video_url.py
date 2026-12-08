"""Add video_url to notes

Revision ID: 002_add_video_url
Revises: 001_initial
Create Date: 2026-12-09
"""
from alembic import op
import sqlalchemy as sa

revision = "002_add_video_url"
down_revision = "001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("notes", sa.Column("video_url", sa.String(500), nullable=True))


def downgrade():
    op.drop_column("notes", "video_url")
