"""Add logo_url to site_settings

Revision ID: 0002_add_logo_url
Revises: 0001_initial_schema
Create Date: 2026-12-30
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0002_add_logo_url"
down_revision: Union[str, None] = "0001_initial_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("site_settings", sa.Column("logo_url", sa.String(length=700), nullable=True))


def downgrade() -> None:
    op.drop_column("site_settings", "logo_url")
