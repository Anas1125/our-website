import uuid
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    return str(uuid.uuid4())


JSONType = JSON().with_variant(JSONB(), "postgresql")


class SiteSettings(Base):
    __tablename__ = "site_settings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    agency_name: Mapped[str] = mapped_column(String(120), nullable=False, default="Crafted Digital Studio")
    logo_url: Mapped[str | None] = mapped_column(String(700), nullable=True)
    badge_text: Mapped[str] = mapped_column(
        String(140), nullable=False, default="Available for New Business Projects"
    )
    whatsapp_number: Mapped[str] = mapped_column(String(32), nullable=False, default="910000000000")
    phone: Mapped[str] = mapped_column(String(40), nullable=False, default="+91 00000 00000")
    email: Mapped[str] = mapped_column(String(160), nullable=False, default="hello@crafteddigital.studio")

    stat_websites: Mapped[str] = mapped_column(String(24), nullable=False, default="15+")
    stat_billing: Mapped[str] = mapped_column(String(24), nullable=False, default="5+")
    stat_custom: Mapped[str] = mapped_column(String(24), nullable=False, default="5+")
    stat_support: Mapped[str] = mapped_column(String(24), nullable=False, default="100%")

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class Demo(Base):
    __tablename__ = "demos"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    category: Mapped[str] = mapped_column(String(48), nullable=False, index=True)
    summary: Mapped[str] = mapped_column(String(280), nullable=False)
    problem_solved: Mapped[str] = mapped_column(Text, nullable=False, default="")
    platform: Mapped[str] = mapped_column(String(80), nullable=False, default="Web App")
    tags: Mapped[list] = mapped_column(JSONType, nullable=False, default=list)
    features: Mapped[list] = mapped_column(JSONType, nullable=False, default=list)
    live_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    mockup_style: Mapped[str] = mapped_column(String(32), nullable=False, default="website")
    image_url: Mapped[str | None] = mapped_column(String(700), nullable=True)

    is_published: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, index=True)
    is_featured_hero: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0, index=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )


class AdminUser(Base):
    __tablename__ = "admin_users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[str] = mapped_column(String(180), nullable=False, unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utc_now)
