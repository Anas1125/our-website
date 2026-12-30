from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


DemoCategory = Literal["Websites", "Billing Softwares", "Custom Software"]
MockupStyle = Literal["website", "billing", "bakery", "weighing", "marketplace", "realestate"]


class SiteSettingsBase(BaseModel):
    agency_name: str = Field(..., min_length=1, max_length=120)
    logo_url: Optional[str] = Field(default=None, max_length=700)
    badge_text: str = Field(..., min_length=1, max_length=140)
    whatsapp_number: str = Field(..., min_length=5, max_length=32)
    phone: str = Field(..., min_length=5, max_length=40)
    email: str = Field(..., min_length=3, max_length=160)
    stat_websites: str = Field(..., min_length=1, max_length=24)
    stat_billing: str = Field(..., min_length=1, max_length=24)
    stat_custom: str = Field(..., min_length=1, max_length=24)
    stat_support: str = Field(..., min_length=1, max_length=24)


class SiteSettingsUpdate(BaseModel):
    agency_name: Optional[str] = Field(default=None, min_length=1, max_length=120)
    logo_url: Optional[str] = Field(default=None, max_length=700)
    badge_text: Optional[str] = Field(default=None, min_length=1, max_length=140)
    whatsapp_number: Optional[str] = Field(default=None, min_length=5, max_length=32)
    phone: Optional[str] = Field(default=None, min_length=3, max_length=40)
    email: Optional[str] = Field(default=None, min_length=3, max_length=160)
    stat_websites: Optional[str] = Field(default=None, min_length=1, max_length=24)
    stat_billing: Optional[str] = Field(default=None, min_length=1, max_length=24)
    stat_custom: Optional[str] = Field(default=None, min_length=1, max_length=24)
    stat_support: Optional[str] = Field(default=None, min_length=1, max_length=24)

    @field_validator("logo_url")
    @classmethod
    def validate_logo_url(cls, value: Optional[str]) -> Optional[str]:
        return _clean_optional_url(value)

    @field_validator("whatsapp_number")
    @classmethod
    def sanitize_whatsapp(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        digits = "".join(ch for ch in value if ch.isdigit())
        if len(digits) < 7:
            raise ValueError("WhatsApp number must contain at least 7 digits.")
        return digits


class SiteSettingsOut(SiteSettingsBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    updated_at: datetime


def _clean_optional_url(value: Optional[str]) -> Optional[str]:
    if value is None:
        return None
    stripped = value.strip()
    if not stripped:
        return None
    if stripped.startswith(("/", "http://", "https://")):
        return stripped
    raise ValueError("URL must start with http://, https://, or /")


def _clean_string_list(values: Optional[List[str]]) -> List[str]:
    if not values:
        return []
    return [str(v).strip() for v in values if str(v).strip()]


class DemoCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=160)
    category: DemoCategory
    summary: str = Field(..., min_length=4, max_length=280)
    problem_solved: str = Field(default="", max_length=2000)
    platform: str = Field(default="Web App", min_length=1, max_length=80)
    tags: List[str] = Field(default_factory=list)
    features: List[str] = Field(default_factory=list)
    live_url: Optional[str] = Field(default=None, max_length=500)
    mockup_style: MockupStyle = "website"
    image_url: Optional[str] = Field(default=None, max_length=700)
    is_published: bool = True
    is_featured_hero: bool = False
    sort_order: int = 0

    @field_validator("live_url", "image_url")
    @classmethod
    def validate_urls(cls, v: Optional[str]) -> Optional[str]:
        return _clean_optional_url(v)

    @field_validator("tags", "features")
    @classmethod
    def validate_lists(cls, v: List[str]) -> List[str]:
        return _clean_string_list(v)


class DemoUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=160)
    category: Optional[DemoCategory] = None
    summary: Optional[str] = Field(default=None, min_length=4, max_length=280)
    problem_solved: Optional[str] = Field(default=None, max_length=2000)
    platform: Optional[str] = Field(default=None, min_length=1, max_length=80)
    tags: Optional[List[str]] = None
    features: Optional[List[str]] = None
    live_url: Optional[str] = Field(default=None, max_length=500)
    mockup_style: Optional[MockupStyle] = None
    image_url: Optional[str] = Field(default=None, max_length=700)
    is_published: Optional[bool] = None
    is_featured_hero: Optional[bool] = None
    sort_order: Optional[int] = None

    @field_validator("live_url", "image_url")
    @classmethod
    def validate_urls(cls, v: Optional[str]) -> Optional[str]:
        return _clean_optional_url(v)

    @field_validator("tags", "features")
    @classmethod
    def validate_lists(cls, v: Optional[List[str]]) -> Optional[List[str]]:
        if v is None:
            return None
        return _clean_string_list(v)


class DemoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    category: str
    summary: str
    problem_solved: str
    platform: str
    tags: List[str]
    features: List[str]
    live_url: Optional[str] = None
    mockup_style: str
    image_url: Optional[str] = None
    is_published: bool
    is_featured_hero: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1, max_length=200)


class AdminUserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    email: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    admin: AdminUserOut


class UploadResponse(BaseModel):
    image_url: str
    storage: str
