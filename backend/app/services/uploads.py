from __future__ import annotations

import hashlib
import re
import uuid
from pathlib import Path
from fastapi import HTTPException, UploadFile, status

from app.config import settings

ALLOWED_MIME_TYPES = {
    "image/png": ".png",
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "application/pdf": ".pdf",
    "text/plain": ".txt",
}

MAGIC_PREFIXES = {
    b"\x89PNG\r\n\x1a\n": "image/png",
    b"\xff\xd8\xff": "image/jpeg",
    b"RIFF": "image/webp",
    b"%PDF": "application/pdf",
}


def sanitize_filename(name: str) -> str:
    base = Path(name).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned[:80] or "evidence"


async def save_validated_upload(file: UploadFile) -> dict[str, str | int]:
    content_type = (file.content_type or "").lower().split(";")[0].strip()
    if content_type not in ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{content_type}'. Allowed: PNG, JPEG, WEBP, PDF, TXT.",
        )

    raw = await file.read()
    if len(raw) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty.")
    if len(raw) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.max_upload_bytes // (1024 * 1024)} MB.",
        )

    # Verify magic bytes for binary formats
    if content_type != "text/plain":
        matched = False
        for prefix, expected_mime in MAGIC_PREFIXES.items():
            if raw.startswith(prefix) and expected_mime == content_type:
                matched = True
                break
        if not matched:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File signature does not match declared MIME type '{content_type}'.",
            )

    file_hash = hashlib.sha256(raw).hexdigest()
    ext = ALLOWED_MIME_TYPES[content_type]
    safe_original = sanitize_filename(file.filename or f"upload{ext}")
    stored_name = f"{uuid.uuid4().hex[:12]}_{safe_original}"
    if not stored_name.endswith(ext):
        stored_name += ext

    dest = settings.upload_path / stored_name
    dest.write_bytes(raw)

    return {
        "original_filename": safe_original,
        "stored_path": str(dest),
        "mime_type": content_type,
        "file_hash": file_hash,
        "size_bytes": len(raw),
    }
