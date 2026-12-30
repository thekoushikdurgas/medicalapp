"""Test data builders for shops, KYC cases and files. They write directly to the database so tests of one feature do not depend on another."""
from __future__ import annotations

import hashlib
import secrets
import string
import uuid
from datetime import date, timedelta
from urllib.parse import urlsplit

from sqlalchemy import insert, update

from app.db import tables as T
from app.services.shops import gstin_check_char
from tests.conftest import PASSWORD, make_user

_rng = secrets.SystemRandom()
PIN = "700001"
STATE = "19"


def new_gstin(state: str = STATE) -> str:
    pan = "".join(_rng.choices(string.ascii_uppercase, k=5)) + "".join(_rng.choices(string.digits, k=4)) + _rng.choice(string.ascii_uppercase)
    body = f"{state}{pan}1Z"
    return body + gstin_check_char(body)


def pdf_bytes(tag: str = "") -> bytes:
    return b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog >>\nendobj\n% " + tag.encode() + b"\ntrailer\n<< /Root 1 0 R >>\n%%EOF\n"


def jpeg_bytes() -> bytes:
    return b"\xff\xd8\xff\xe0\x00\x10JFIF" + bytes(range(40)) + b"\xff\xd9"


def png_bytes() -> bytes:
    return b"\x89PNG\r\n\x1a\n" + b"\x00\x00\x00\rIHDR" + bytes(13) + b"\x00\x00\x00\x00" + b"\x00\x00\x00\x00IEND\xaeB`\x82"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


async def ensure_served_pincode(db, warehouse_id: uuid.UUID, pincode: str = PIN) -> None:
    async with db.transaction() as c:
        from sqlalchemy.dialects.postgresql import insert as pg_insert
        await c.execute(pg_insert(T.service_area_pincodes).values(pincode=pincode, warehouse_id=warehouse_id).on_conflict_do_nothing())


async def make_shop(db, *, kyc: str = "DRAFT", name: str = "shop", home_warehouse: uuid.UUID | None = None, licence_valid_until: date | None = None,
                    shop_status: str = "ACTIVE", trade_hold: bool = False) -> dict:
    """A SHOPKEEPER user with an owned shop and a KYC case. kyc='VERIFIED' also gives a valid, accepted primary drug licence."""
    user = await make_user(db, "SHOPKEEPER", name=name, password=PASSWORD)
    gstin = new_gstin() if kyc != "DRAFT" else None
    async with db.transaction() as c:
        shop_id = (await c.execute(insert(T.shops).values(
            code="T-" + uuid.uuid4().hex[:8].upper(), legal_name=f"{name} Chemist", owner_user_id=user["id"], kyc_status=kyc, status=shop_status, gstin=gstin, pan=gstin[2:12] if gstin else None,
            phone="+9198" + "".join(_rng.choices(string.digits, k=8)), home_warehouse_id=home_warehouse, trade_hold=trade_hold,
            trade_hold_reason="test hold" if trade_hold else None).returning(T.shops.c.id))).scalar_one()
        await c.execute(insert(T.shop_members).values(shop_id=shop_id, user_id=user["id"], member_role="OWNER", status="ACTIVE"))
        case_id = (await c.execute(insert(T.kyc_cases).values(shop_id=shop_id, attempt_no=1, status="DRAFT" if kyc == "DRAFT" else kyc).returning(T.kyc_cases.c.id))).scalar_one()
        if kyc == "VERIFIED":
            await c.execute(insert(T.shop_licences).values(shop_id=shop_id, licence_type="DRUG_LICENCE_RETAIL", licence_no="DL-" + uuid.uuid4().hex[:6], issued_on=date.today() - timedelta(days=30),
                                                           valid_until=licence_valid_until or date.today() + timedelta(days=365), is_primary=True, verification_status="ACCEPTED"))
            await c.execute(update(T.shops).where(T.shops.c.id == shop_id).values(verified_at=T.shops.c.created_at))
    return {"user": user, "email": user["email"], "shop_id": shop_id, "case_id": case_id, "gstin": gstin}


async def add_clean_file(db, settings, shop: dict, *, purpose: str = "KYC_DOCUMENT", data: bytes | None = None, ctype: str = "application/pdf",
                         uploaded_by: uuid.UUID | None = None, owner_shop: bool = True) -> uuid.UUID:
    """A stored, scanned file, bypassing the upload endpoint (used to arrange cases for review tests)."""
    from app.services.storage import FilesystemStorage
    body = data or pdf_bytes(uuid.uuid4().hex)
    fid = uuid.uuid4()
    key = f"{purpose.lower()}/{shop['shop_id']}/{fid}"
    await FilesystemStorage(settings.storage_dir).put(key, body)
    async with db.transaction() as c:
        await c.execute(insert(T.files).values(id=fid, storage_key=key, content_type=ctype, size_bytes=len(body), sha256=sha(body), purpose=purpose, scan_status="CLEAN",
                                               uploaded_by=uploaded_by or shop["user"]["id"], owner_shop_id=shop["shop_id"] if owner_shop else None))
    return fid

async def query_one(db, q):
    async with db.transaction() as c:
        return (await c.execute(q)).mappings().first()


async def query_all(db, q):
    async with db.transaction() as c:
        return (await c.execute(q)).mappings().all()


def path_and_query(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.path}?{parts.query}"

