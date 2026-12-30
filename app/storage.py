import io
import uuid
from pathlib import Path

from fastapi import HTTPException, Request, UploadFile, status

from app.config import UPLOADS_DIR, get_settings

ALLOWED_CONTENT_TYPES = {
    "image/jpeg": ".jpg",
    "image/jpg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif",
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


def _resolve_backend() -> str:
    settings = get_settings()
    explicit = (settings.storage_backend or "").strip().lower()
    if explicit in {"cloudinary", "s3", "r2", "local"}:
        return "s3" if explicit == "r2" else explicit

    if (
        settings.cloudinary_cloud_name
        and settings.cloudinary_api_key
        and settings.cloudinary_api_secret
    ):
        return "cloudinary"

    if (
        settings.s3_bucket_name
        and settings.s3_access_key_id
        and settings.s3_secret_access_key
    ):
        return "s3"

    return "local"


def _validate_image(file: UploadFile, content: bytes) -> str:
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Image must be 5 MB or smaller.",
        )

    ext = Path(file.filename or "").suffix.lower()
    content_type = (file.content_type or "").lower()

    if content_type in ALLOWED_CONTENT_TYPES:
        return ext if ext in ALLOWED_EXTENSIONS else ALLOWED_CONTENT_TYPES[content_type]
    if ext in ALLOWED_EXTENSIONS:
        return ext

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="Only PNG, JPG, WebP, or GIF images are allowed.",
    )


def _upload_cloudinary(content: bytes, filename: str) -> str:
    import cloudinary
    import cloudinary.uploader

    settings = get_settings()
    cloudinary.config(
        cloud_name=settings.cloudinary_cloud_name,
        api_key=settings.cloudinary_api_key,
        api_secret=settings.cloudinary_api_secret,
        secure=True,
    )
    result = cloudinary.uploader.upload(
        io.BytesIO(content),
        folder=settings.cloudinary_folder or "agency-demos",
        public_id=Path(filename).stem,
        resource_type="image",
        overwrite=True,
    )
    secure_url = result.get("secure_url")
    if not secure_url:
        raise HTTPException(status_code=500, detail="Cloudinary upload failed to return a URL.")
    return secure_url


def _upload_s3(content: bytes, filename: str, content_type: str) -> str:
    import boto3

    settings = get_settings()
    client_kwargs = {
        "aws_access_key_id": settings.s3_access_key_id,
        "aws_secret_access_key": settings.s3_secret_access_key,
        "region_name": settings.s3_region or "auto",
    }
    if settings.s3_endpoint_url:
        client_kwargs["endpoint_url"] = settings.s3_endpoint_url

    client = boto3.client("s3", **client_kwargs)
    object_key = f"demos/{filename}"
    client.put_object(
        Bucket=settings.s3_bucket_name,
        Key=object_key,
        Body=content,
        ContentType=content_type or "application/octet-stream",
    )

    if settings.s3_public_base_url:
        return f"{settings.s3_public_base_url.rstrip('/')}/{object_key}"
    if settings.s3_endpoint_url:
        return f"{settings.s3_endpoint_url.rstrip('/')}/{settings.s3_bucket_name}/{object_key}"
    return f"https://{settings.s3_bucket_name}.s3.{settings.s3_region}.amazonaws.com/{object_key}"


def _upload_local(content: bytes, filename: str, request: Request) -> str:
    settings = get_settings()
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    target = UPLOADS_DIR / filename
    target.write_bytes(content)

    if settings.public_base_url:
        return f"{settings.public_base_url.rstrip('/')}/uploads/{filename}"
    base = str(request.base_url).rstrip("/")
    return f"{base}/uploads/{filename}"


async def save_uploaded_image(file: UploadFile, request: Request) -> tuple[str, str]:
    content = await file.read()
    ext = _validate_image(file, content)
    filename = f"{uuid.uuid4().hex}{ext}"
    backend = _resolve_backend()

    try:
        if backend == "cloudinary":
            url = _upload_cloudinary(content, filename)
            return url, "cloudinary"
        if backend == "s3":
            url = _upload_s3(content, filename, file.content_type or "image/png")
            return url, "s3"
        url = _upload_local(content, filename, request)
        return url, "local"
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image via {backend}: {exc}",
        ) from exc
