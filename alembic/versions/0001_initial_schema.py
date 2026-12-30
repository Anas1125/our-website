"""Initial schema: site_settings, demos, admin_users

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-30
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

json_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")


def upgrade() -> None:
    op.create_table(
        "site_settings",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("agency_name", sa.String(length=120), nullable=False),
        sa.Column("badge_text", sa.String(length=140), nullable=False),
        sa.Column("whatsapp_number", sa.String(length=32), nullable=False),
        sa.Column("phone", sa.String(length=40), nullable=False),
        sa.Column("email", sa.String(length=160), nullable=False),
        sa.Column("stat_websites", sa.String(length=24), nullable=False),
        sa.Column("stat_billing", sa.String(length=24), nullable=False),
        sa.Column("stat_custom", sa.String(length=24), nullable=False),
        sa.Column("stat_support", sa.String(length=24), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "demos",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("category", sa.String(length=48), nullable=False),
        sa.Column("summary", sa.String(length=280), nullable=False),
        sa.Column("problem_solved", sa.Text(), nullable=False),
        sa.Column("platform", sa.String(length=80), nullable=False),
        sa.Column("tags", json_type, nullable=False),
        sa.Column("features", json_type, nullable=False),
        sa.Column("live_url", sa.String(length=500), nullable=True),
        sa.Column("mockup_style", sa.String(length=32), nullable=False),
        sa.Column("image_url", sa.String(length=700), nullable=True),
        sa.Column("is_published", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("is_featured_hero", sa.Boolean(), nullable=False, server_default=sa.text("false")),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_demos_category", "demos", ["category"], unique=False)
    op.create_index("ix_demos_is_published", "demos", ["is_published"], unique=False)
    op.create_index("ix_demos_is_featured_hero", "demos", ["is_featured_hero"], unique=False)
    op.create_index("ix_demos_sort_order", "demos", ["sort_order"], unique=False)

    op.create_table(
        "admin_users",
        sa.Column("id", sa.String(length=36), nullable=False),
        sa.Column("email", sa.String(length=180), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index("ix_admin_users_email", "admin_users", ["email"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_admin_users_email", table_name="admin_users")
    op.drop_table("admin_users")

    op.drop_index("ix_demos_sort_order", table_name="demos")
    op.drop_index("ix_demos_is_featured_hero", table_name="demos")
    op.drop_index("ix_demos_is_published", table_name="demos")
    op.drop_index("ix_demos_category", table_name="demos")
    op.drop_table("demos")

    op.drop_table("site_settings")
