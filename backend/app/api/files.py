"""REST edge for file transfer (ADR-0104, ADR-0111): signed upload and authorised download. Business operations stay in GraphQL."""
from __future__ import annotations

import uuid

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, Response
from sqlalchemy import and_, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError
from app.core.security import decode_access_token
from app.db import tables as T
from app.services import storage as st
from app.services.audit import write_audit
from app.services.policy import Principal, load_principal
from app.services.shops import shop_scope_clause

router = APIRouter()
NO_STORE = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}


def _ctx(request: Request) -> RequestContext:
    cid = request.headers.get("x-correlation-id", "")
    try:
        cid = str(uuid.UUID(cid))
    except ValueError:
        cid = str(uuid.uuid4())
    auth = request.headers.get("authorization", "")
    return RequestContext(db=request.app.state.db, settings=request.app.state.settings, correlation_id=cid, ip_address=request.client.host if request.client else None,
                          user_agent=request.headers.get("user-agent"), bearer_token=auth[7:].strip() if auth.lower().startswith("bearer ") else None)


def _error(ctx: RequestContext, exc: DomainError) -> JSONResponse:
    body = {"code": exc.code, "message": str(exc), "correlationId": ctx.correlation_id}
    if exc.fields:
        body["fields"] = exc.fields
    return JSONResponse(body, status_code=exc.http, headers={**NO_STORE, "X-Correlation-Id": ctx.correlation_id})


@router.put("/v1/uploads/{file_id}")
async def upload_file_content(file_id: uuid.UUID, request: Request, exp: int = 0, sig: str = ""):
    ctx = _ctx(request)
    try:
        settings = ctx.settings
        ctype = (request.headers.get("content-type") or "").split(";")[0].strip().lower()
        declared = request.headers.get("content-length")
        if declared and declared.isdigit() and int(declared) > settings.max_upload_bytes:
            raise DomainError("FILE_TOO_LARGE")
        chunks, total = [], 0
        async for chunk in request.stream():
            total += len(chunk)
            if total > settings.max_upload_bytes:
                raise DomainError("FILE_TOO_LARGE")
            chunks.append(chunk)
        data = b"".join(chunks)

        async with ctx.db.transaction() as conn:
            row = (await conn.execute(select(T.files).where(T.files.c.id == file_id).with_for_update())).mappings().first()
            # One answer for every failure of the signed link, so a caller cannot probe which files exist.
            if row is None or not st.verify_upload(settings.derived_key("files"), file_id=file_id, exp=exp, sig=sig, sha256=row["sha256"], size=row["size_bytes"],
                                                    content_type=row["content_type"]):
                raise DomainError("FORBIDDEN", "The upload link is invalid or has expired.")
            if row["scan_status"] != "PENDING_SCAN" or await _store(settings).exists(row["storage_key"]):
                raise DomainError("INVALID_STATE_TRANSITION", "This file already has content.")
            if ctype != row["content_type"]:
                raise DomainError("FILE_REJECTED", "The content type does not match the one declared for this upload.")
            if len(data) != row["size_bytes"] or hashlib_sha256(data) != row["sha256"]:
                raise DomainError("FILE_REJECTED", "The size or SHA-256 does not match the values declared for this upload.")
            if st.sniff(data) != row["content_type"]:
                await conn.execute(update(T.files).where(T.files.c.id == file_id).values(scan_status="REJECTED"))
                await write_audit(conn, ctx, action="file.upload_rejected", entity_type="file", entity_id=file_id, actor_user_id=row["uploaded_by"], shop_id=row["owner_shop_id"],
                                  reason="CONTENT_TYPE_MISMATCH")
                result = "REJECTED"
            else:
                result = st.scan_content(row["content_type"], data)
                if result == "CLEAN":
                    await _store(settings).put(row["storage_key"], data)
                await conn.execute(update(T.files).where(T.files.c.id == file_id).values(scan_status=result))
                await write_audit(conn, ctx, action="file.upload", entity_type="file", entity_id=file_id, actor_user_id=row["uploaded_by"], shop_id=row["owner_shop_id"],
                                  after={"scanStatus": result, "sizeBytes": row["size_bytes"], "purpose": row["purpose"]})
        if result != "CLEAN":
            raise DomainError("FILE_REJECTED", "The file did not pass the content check.")
        return Response(status_code=204, headers={**NO_STORE, "X-Correlation-Id": ctx.correlation_id})
    except DomainError as exc:
        return _error(ctx, exc)


@router.get("/v1/files/{file_id}/content")
async def download_file(file_id: uuid.UUID, request: Request):
    ctx = _ctx(request)
    try:
        if not ctx.bearer_token:
            raise DomainError("UNAUTHENTICATED")
        try:
            claims = decode_access_token(ctx.settings.jwt_secret, ctx.bearer_token)
        except Exception as exc:
            raise DomainError("UNAUTHENTICATED") from exc
        async with ctx.db.transaction() as conn:
            principal = await load_principal(conn, user_id=uuid.UUID(claims["sub"]), session_id=uuid.UUID(claims["sid"]))
            ctx.principal = principal
            row = (await conn.execute(select(T.files).where(T.files.c.id == file_id))).mappings().first()
            if row is None or not await _may_read(conn, principal, row):
                raise DomainError("NOT_FOUND")
            if row["scan_status"] != "CLEAN":
                raise DomainError("FILE_NOT_CLEAN")
            data = await _store(ctx.settings).get(row["storage_key"])
            if data is None:
                raise DomainError("NOT_FOUND")
            await write_audit(conn, ctx, action="file.download", entity_type="file", entity_id=file_id, shop_id=row["owner_shop_id"], after={"purpose": row["purpose"]})
        return Response(data, media_type=row["content_type"], headers={**NO_STORE, "Content-Disposition": f'attachment; filename="{file_id}"',
                                                                         "X-Correlation-Id": ctx.correlation_id})
    except DomainError as exc:
        return _error(ctx, exc)


async def _may_read(conn, p: Principal, row) -> bool:
    purpose = row["purpose"]
    if purpose == "KYC_DOCUMENT":
        shop_id = row["owner_shop_id"]
        if shop_id is None:
            return False
        if p.role == "SHOPKEEPER":
            return shop_id in p.shop_ids
        if p.role == "SUPER_ADMIN":
            return True
        if p.role == "ADMIN":
            clause = shop_scope_clause(p)
            return (await conn.execute(select(T.shops.c.id).where(and_(T.shops.c.id == shop_id, clause)))).first() is not None
        return False
    if purpose == "RIDER_DOCUMENT":
        if p.role == "DELIVERY":
            return row["uploaded_by"] == p.user_id
        if p.role == "SUPER_ADMIN":
            return True
        if p.role == "ADMIN":
            from app.services.onboarding import rider_in_scope  # local import: onboarding imports this module's helpers indirectly
            prof = (await conn.execute(select(T.rider_profiles).select_from(T.rider_documents.join(T.rider_profiles, T.rider_profiles.c.id == T.rider_documents.c.rider_profile_id))
                                       .where(T.rider_documents.c.file_id == row["id"]))).mappings().first()
            return prof is not None and await rider_in_scope(conn, p, prof)
        return False
    return row["uploaded_by"] == p.user_id or p.role == "SUPER_ADMIN"


def _store(settings) -> st.FilesystemStorage:
    return st.FilesystemStorage(settings.storage_dir)


def hashlib_sha256(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()
