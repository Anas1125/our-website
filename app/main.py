from typing import List

from fastapi import Depends, FastAPI, File, HTTPException, Request, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import asc, text
from sqlalchemy.orm import Session

from app.config import UPLOADS_DIR, get_settings
from app.database import get_db
from app.models import AdminUser, Demo, SiteSettings
from app.schemas import (
    AdminUserOut,
    DemoCreate,
    DemoOut,
    DemoUpdate,
    LoginRequest,
    SiteSettingsOut,
    SiteSettingsUpdate,
    TokenResponse,
    UploadResponse,
)
from app.security import create_access_token, get_current_admin, verify_password
from app.storage import save_uploaded_image

settings = get_settings()

app = FastAPI(
    title="Crafted Digital Studio API",
    description="Backend API & CMS for the agency showcase backed by Neon PostgreSQL.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(UPLOADS_DIR)), name="uploads")


def get_or_create_settings(db: Session) -> SiteSettings:
    row = db.query(SiteSettings).filter(SiteSettings.id == 1).first()
    if row is None:
        row = SiteSettings(id=1)
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


@app.get("/api/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "connected"}


# ---------------------------------------------------------------------------
# Public Endpoints
# ---------------------------------------------------------------------------


@app.get("/api/settings", response_model=SiteSettingsOut, tags=["Public"])
def read_settings(db: Session = Depends(get_db)):
    return get_or_create_settings(db)


@app.get("/api/demos", response_model=List[DemoOut], tags=["Public"])
def list_published_demos(db: Session = Depends(get_db)):
    return (
        db.query(Demo)
        .filter(Demo.is_published.is_(True))
        .order_by(asc(Demo.sort_order), asc(Demo.created_at))
        .all()
    )


# ---------------------------------------------------------------------------
# Auth Endpoints
# ---------------------------------------------------------------------------


@app.post("/api/auth/login", response_model=TokenResponse, tags=["Auth"])
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    admin = db.query(AdminUser).filter(AdminUser.email == email).first()
    if admin is None or not verify_password(payload.password, admin.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token, expires_in = create_access_token(subject=admin.id, email=admin.email)
    return TokenResponse(
        access_token=token,
        expires_in=expires_in,
        admin=AdminUserOut.model_validate(admin),
    )


@app.get("/api/auth/me", response_model=AdminUserOut, tags=["Auth"])
def get_me(current_admin: AdminUser = Depends(get_current_admin)):
    return current_admin


# ---------------------------------------------------------------------------
# Admin CMS Endpoints (JWT Protected)
# ---------------------------------------------------------------------------


@app.get("/api/admin/demos", response_model=List[DemoOut], tags=["Admin"])
def admin_list_demos(
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    return db.query(Demo).order_by(asc(Demo.sort_order), asc(Demo.created_at)).all()


@app.post(
    "/api/admin/demos",
    response_model=DemoOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Admin"],
)
def admin_create_demo(
    payload: DemoCreate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    demo = Demo(**payload.model_dump())
    db.add(demo)
    db.commit()
    db.refresh(demo)
    return demo


@app.patch("/api/admin/demos/{demo_id}", response_model=DemoOut, tags=["Admin"])
def admin_update_demo(
    demo_id: str,
    payload: DemoUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    demo = db.query(Demo).filter(Demo.id == demo_id).first()
    if demo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo not found.")

    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(demo, field, value)

    db.commit()
    db.refresh(demo)
    return demo


@app.delete("/api/admin/demos/{demo_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Admin"])
def admin_delete_demo(
    demo_id: str,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    demo = db.query(Demo).filter(Demo.id == demo_id).first()
    if demo is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo not found.")

    db.delete(demo)
    db.commit()
    return None


@app.post("/api/admin/upload", response_model=UploadResponse, tags=["Admin"])
async def admin_upload_screenshot(
    request: Request,
    file: UploadFile = File(...),
    _: AdminUser = Depends(get_current_admin),
):
    image_url, storage_name = await save_uploaded_image(file, request)
    return UploadResponse(image_url=image_url, storage=storage_name)


@app.patch("/api/admin/settings", response_model=SiteSettingsOut, tags=["Admin"])
def admin_update_settings(
    payload: SiteSettingsUpdate,
    db: Session = Depends(get_db),
    _: AdminUser = Depends(get_current_admin),
):
    row = get_or_create_settings(db)
    update_data = payload.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(row, field, value)

    db.commit()
    db.refresh(row)
    return row
