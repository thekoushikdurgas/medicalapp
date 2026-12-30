"""REST endpoints for bill upload / parse (multipart)."""

from __future__ import annotations

import uuid
from typing import Annotated, Any

import jwt
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel
from sqlalchemy import select

from app.core.security import decode_access_token
from app.db.models import BillDocClass, BillDocument, BillParseStatus, User, UserRole
from app.db.session import AsyncSessionLocal
from app.services.bill_parser import parse_bill_file
from app.services.bill_storage import save_bill_bytes

router = APIRouter(prefix="/api/bills", tags=["bills"])
bearer = HTTPBearer(auto_error=False)

ALLOWED_ROLES = {
    UserRole.SUPER_ADMIN.value,
    UserRole.ADMIN.value,
    UserRole.WAREHOUSE.value,
}
ALLOWED_CONTENT = {
    "application/pdf",
    "image/jpeg",
    "image/jpg",
    "image/png",
    "image/webp",
}


class BillDocumentOut(BaseModel):
    id: str
    original_filename: str
    content_type: str
    storage_path: str
    doc_class: str
    parse_status: str
    parsed_json: dict[str, Any] | None = None
    committed_ref_type: str | None = None
    committed_ref_id: str | None = None
    error_message: str | None = None


async def _require_staff(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> User:
    if not credentials or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Authentication required")
    try:
        payload = decode_access_token(credentials.credentials)
    except (jwt.InvalidTokenError, ValueError, TypeError) as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired token") from exc
    role = payload.get("role")
    user_id = payload.get("sub")
    if not role or not user_id or role not in ALLOWED_ROLES:
        raise HTTPException(status_code=403, detail="Admin/Warehouse only")
    async with AsyncSessionLocal() as db:
        user = (
            await db.execute(select(User).where(User.id == uuid.UUID(str(user_id))))
        ).scalar_one_or_none()
        if user is None or not user.is_active:
            raise HTTPException(status_code=401, detail="User not found or inactive")
        # Detach for use outside session
        db.expunge(user)
        return user


def _to_out(bill: BillDocument) -> BillDocumentOut:
    return BillDocumentOut(
        id=str(bill.id),
        original_filename=bill.original_filename,
        content_type=bill.content_type,
        storage_path=bill.storage_path,
        doc_class=bill.doc_class.value,
        parse_status=bill.parse_status.value,
        parsed_json=bill.parsed_json,
        committed_ref_type=bill.committed_ref_type,
        committed_ref_id=str(bill.committed_ref_id) if bill.committed_ref_id else None,
        error_message=bill.error_message,
    )


@router.post("/upload", response_model=BillDocumentOut)
async def upload_bill(
    file: Annotated[UploadFile, File()],
    caller: Annotated[User, Depends(_require_staff)],
    auto_parse: bool = True,
):
    content_type = (file.content_type or "application/octet-stream").lower()
    filename = file.filename or "upload.bin"
    if content_type not in ALLOWED_CONTENT and not filename.lower().endswith(
        (".pdf", ".jpg", ".jpeg", ".png", ".webp")
    ):
        raise HTTPException(status_code=400, detail="Only PDF/JPEG/PNG bill files are accepted")

    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(raw) > 15 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large (max 15MB)")

    if content_type not in ALLOWED_CONTENT:
        if filename.lower().endswith(".pdf"):
            content_type = "application/pdf"
        elif filename.lower().endswith((".jpg", ".jpeg")):
            content_type = "image/jpeg"
        elif filename.lower().endswith(".png"):
            content_type = "image/png"

    rel_path, _ = save_bill_bytes(raw, filename, content_type)
    async with AsyncSessionLocal() as db:
        bill = BillDocument(
            original_filename=filename,
            content_type=content_type,
            storage_path=rel_path,
            doc_class=BillDocClass.UNKNOWN,
            parse_status=BillParseStatus.UPLOADED,
            uploaded_by=caller.id,
        )
        if auto_parse:
            try:
                draft = parse_bill_file(
                    filename=filename,
                    content_type=content_type,
                    file_bytes=raw,
                    storage_path=rel_path,
                )
                bill.parsed_json = draft
                bill.doc_class = BillDocClass(draft.get("doc_class", "UNKNOWN"))
                bill.parse_status = BillParseStatus.NEEDS_REVIEW
            except Exception as exc:  # noqa: BLE001 — surface parse failure on document
                bill.parse_status = BillParseStatus.FAILED
                bill.error_message = str(exc)
        db.add(bill)
        await db.commit()
        await db.refresh(bill)
        return _to_out(bill)


@router.get("", response_model=list[BillDocumentOut])
async def list_bills(caller: Annotated[User, Depends(_require_staff)], limit: int = 30):
    del caller  # auth gate only
    async with AsyncSessionLocal() as db:
        rows = (
            await db.execute(
                select(BillDocument).order_by(BillDocument.created_at.desc()).limit(min(limit, 100))
            )
        ).scalars().all()
        return [_to_out(b) for b in rows]


@router.get("/{bill_id}", response_model=BillDocumentOut)
async def get_bill(bill_id: uuid.UUID, caller: Annotated[User, Depends(_require_staff)]):
    del caller
    async with AsyncSessionLocal() as db:
        bill = (
            await db.execute(select(BillDocument).where(BillDocument.id == bill_id))
        ).scalar_one_or_none()
        if bill is None:
            raise HTTPException(status_code=404, detail="Bill not found")
        return _to_out(bill)
