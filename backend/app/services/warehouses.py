"""Warehouse master and operating policy (FR-INV-01).

Rules: the warehouse code is unique and immutable; deactivation or closure is blocked while stock or open orders exist; a pincode has exactly one serving warehouse
(assumption A3). SUPER_ADMIN creates warehouses and changes status, branch, GST registration and service pincodes; ADMIN edits the descriptive details and zones of
warehouses in the assigned scope and may tune the operating policy there. Zones are only added or renamed: no operation removes a zone, because stock audits reference them.
"""
from __future__ import annotations

import re
import uuid
from typing import Any

from sqlalchemy import and_, delete, exists, func, insert, select, update
from sqlalchemy.exc import IntegrityError

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import write_audit
from app.services.policy import require_warehouse
from app.services.shops import clean_phone, parse_uuid
from app.services.validate import Problems

W = T.warehouses
_CODE = re.compile(r"^[A-Z][A-Z0-9-]{1,19}$")
_ZONE_CODE = re.compile(r"^[A-Z0-9][A-Z0-9_-]{0,19}$")
_STATE = re.compile(r"^[0-9]{2}$")
_PIN = re.compile(r"^[0-9]{6}$")
FINISHED_ORDER_STATES = ("DELIVERED", "CANCELLED", "PARTIALLY_DELIVERED")


def _clean(input: dict, pr: Problems) -> dict[str, Any]:
    out = {
        "code": pr.pattern(input.get("code"), "input.code", _CODE, "warehouse code (2 to 20 capitals, digits, hyphen)", required=True, upper=True),
        "name": pr.text(input.get("name"), "input.name", required=True, maxlen=150),
        "state_code": pr.pattern(input.get("stateCode"), "input.stateCode", _STATE, "2-digit GST state code", required=True),
        "pincode": pr.pattern(input.get("pincode"), "input.pincode", _PIN, "6-digit PIN code"),
        "address_line1": pr.text(input.get("addressLine1"), "input.addressLine1", maxlen=200),
        "city": pr.text(input.get("city"), "input.city", maxlen=100),
    }
    zones, seen = [], set()
    for i, z in enumerate(input.get("zones") or []):
        zc = pr.pattern(z.get("code"), f"input.zones[{i}].code", _ZONE_CODE, "zone code", required=True, upper=True)
        zn = pr.text(z.get("name"), f"input.zones[{i}].name", required=True, maxlen=100)
        if zc and zc in seen:
            pr.add(f"input.zones[{i}].code", "DUPLICATE", "This zone code is listed more than once.")
        seen.add(zc)
        zones.append({"code": zc, "name": zn, "zone_type": z.get("zoneType")})
    pins, pseen = None, set()
    if input.get("servicePincodes") is not None:
        pins = []
        for i, pc in enumerate(input["servicePincodes"]):
            v = (pc or "").strip()
            if not _PIN.match(v):
                pr.add(f"input.servicePincodes[{i}]", "PIN_FORMAT", "A PIN code has 6 digits.")
            elif v in pseen:
                pr.add(f"input.servicePincodes[{i}]", "DUPLICATE", "This PIN code is listed more than once.")
            else:
                pins.append(v)
            pseen.add(v)
    out["zones"], out["pins"] = zones, pins
    return out


async def _check_parents(conn, branch_id: uuid.UUID, gst_id: uuid.UUID, state_code: str, pr: Problems) -> None:
    b = (await conn.execute(select(T.branches.c.status).where(T.branches.c.id == branch_id))).scalar_one_or_none()
    if b != "ACTIVE":
        pr.add("input.branchId", "UNKNOWN" if b is None else "INACTIVE", "Choose an active branch.")
    g = (await conn.execute(select(T.gst_registrations).where(T.gst_registrations.c.id == gst_id))).mappings().first()
    if g is None or not g["is_active"]:
        pr.add("input.gstRegistrationId", "UNKNOWN" if g is None else "INACTIVE", "Choose an active GST registration.")
    elif g["state_code"] != state_code:
        pr.add("input.stateCode", "GST_STATE_MISMATCH", f"The state code must match the GST registration ({g['state_code']}).")


async def _claim_pincodes(conn, warehouse_id: uuid.UUID | None, pins: list[str], pr: Problems) -> None:
    if not pins:
        return
    taken = (await conn.execute(select(T.service_area_pincodes.c.pincode, T.service_area_pincodes.c.warehouse_id).where(T.service_area_pincodes.c.pincode.in_(pins)))).all()
    for pin, wh in taken:
        if wh != warehouse_id:
            pr.add("input.servicePincodes", "TAKEN", f"PIN code {pin} is already served by another warehouse.")


async def _write_zones(conn, warehouse_id: uuid.UUID, zones: list[dict]) -> None:
    Z = T.warehouse_zones
    for z in zones:
        existing = (await conn.execute(select(Z).where(and_(Z.c.warehouse_id == warehouse_id, Z.c.code == z["code"])).with_for_update())).mappings().first()
        if existing is None:
            await conn.execute(insert(Z).values(warehouse_id=warehouse_id, **z))
        elif existing["name"] != z["name"] or existing["zone_type"] != z["zone_type"]:
            await conn.execute(update(Z).where(Z.c.id == existing["id"]).values(name=z["name"], zone_type=z["zone_type"]))


async def create_warehouse(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    conn = ctx.tx
    pr = Problems()
    c = _clean(input, pr)
    phone_raw = input.get("phone")
    branch_id = parse_uuid(input["branchId"], "input.branchId")
    gst_id = parse_uuid(input["gstRegistrationId"], "input.gstRegistrationId")
    status = input.get("status") or "ACTIVE"
    if status == "CLOSED":
        pr.add("input.status", "STATUS_ON_CREATE", "A new warehouse is active or inactive.")
    pr.raise_if_any()
    c["phone"] = clean_phone(phone_raw, "input.phone")
    if c["state_code"]:
        await _check_parents(conn, branch_id, gst_id, c["state_code"], pr)
    await _claim_pincodes(conn, None, c["pins"] or [], pr)
    pr.raise_if_any()
    if (await conn.execute(select(W.c.id).where(W.c.code == c["code"]))).first():
        raise DomainError("DUPLICATE", fields=[field_error("input.code", "DUPLICATE", "A warehouse with this code already exists.")])
    try:
        wid = (await conn.execute(insert(W).values(branch_id=branch_id, gst_registration_id=gst_id, status=status, code=c["code"], name=c["name"], state_code=c["state_code"],
                                                   pincode=c["pincode"], address_line1=c["address_line1"], city=c["city"], phone=c["phone"]).returning(W.c.id))).scalar_one()
        await conn.execute(insert(T.warehouse_policies).values(warehouse_id=wid))  # column defaults are the documented policy defaults
        await _write_zones(conn, wid, c["zones"])
        for pin in c["pins"] or []:
            await conn.execute(insert(T.service_area_pincodes).values(pincode=pin, warehouse_id=wid))
    except IntegrityError as exc:
        raise DomainError("DUPLICATE", fields=[field_error("input.code", "DUPLICATE", "The warehouse code or a PIN code is already in use.")]) from exc
    await write_audit(conn, ctx, action="warehouse.create", entity_type="warehouse", entity_id=wid, warehouse_id=wid,
                      after={"code": c["code"], "name": c["name"], "branchId": branch_id, "status": status, "zones": len(c["zones"]), "servicePincodes": len(c["pins"] or [])})
    return to_gql((await conn.execute(select(W).where(W.c.id == wid))).mappings().one())


async def _blockers(conn, warehouse_id: uuid.UUID) -> list[str]:
    out = []
    if (await conn.execute(select(func.coalesce(func.sum(T.stock_balances.c.qty_on_hand), 0)).where(T.stock_balances.c.warehouse_id == warehouse_id))).scalar_one() > 0:
        out.append("HAS_STOCK")
    if (await conn.execute(select(exists().where(and_(T.orders.c.warehouse_id == warehouse_id, T.orders.c.status.notin_(FINISHED_ORDER_STATES)))))).scalar_one():
        out.append("HAS_OPEN_ORDERS")
    return out


async def update_warehouse(ctx: RequestContext, *, id: str, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    wid = parse_uuid(id, "id")
    row = (await conn.execute(select(W).where(W.c.id == wid).with_for_update())).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")
    require_warehouse(p, wid)
    if input.get("expectedVersion") is None:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.expectedVersion", "REQUIRED", "Give the version you are editing.")])
    if row["version"] != input["expectedVersion"]:
        raise DomainError("VERSION_CONFLICT")
    pr = Problems()
    c = _clean(input, pr)
    pr.raise_if_any()
    if c["code"] != row["code"]:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.code", "IMMUTABLE", "The warehouse code cannot be changed.")])
    phone = clean_phone(input.get("phone"), "input.phone")
    branch_id = parse_uuid(input["branchId"], "input.branchId")
    gst_id = parse_uuid(input["gstRegistrationId"], "input.gstRegistrationId")
    status = input.get("status") or row["status"]
    super_only = []
    if branch_id != row["branch_id"] or gst_id != row["gst_registration_id"] or c["state_code"] != row["state_code"]:
        super_only.append("branch, GST registration or state")
    if status != row["status"]:
        super_only.append("status")
    if c["pins"] is not None:
        current_pins = set((await conn.execute(select(T.service_area_pincodes.c.pincode).where(T.service_area_pincodes.c.warehouse_id == wid))).scalars().all())
        if set(c["pins"]) != current_pins:
            super_only.append("service pincodes")
    if super_only and p.role != "SUPER_ADMIN":
        raise DomainError("FORBIDDEN", f"Only a super administrator can change the {', '.join(super_only)}.")
    if status != row["status"]:
        if row["status"] == "CLOSED":
            raise DomainError("INVALID_STATE_TRANSITION", details={"from": "CLOSED", "to": status})
        if status in ("INACTIVE", "CLOSED"):
            blockers = await _blockers(conn, wid)
            if blockers:
                raise DomainError("VALIDATION_FAILED", fields=[field_error("input.status", b, "The warehouse still holds stock." if b == "HAS_STOCK" else "The warehouse still has open orders.") for b in blockers])
    if branch_id != row["branch_id"] or gst_id != row["gst_registration_id"] or c["state_code"] != row["state_code"]:
        await _check_parents(conn, branch_id, gst_id, c["state_code"], pr)
    await _claim_pincodes(conn, wid, c["pins"] or [], pr)
    pr.raise_if_any()

    values = {"branch_id": branch_id, "gst_registration_id": gst_id, "status": status, "name": c["name"], "state_code": c["state_code"], "pincode": c["pincode"],
              "address_line1": c["address_line1"], "city": c["city"], "phone": phone}
    diff = {k: v for k, v in values.items() if row[k] != v}
    if diff:
        await conn.execute(update(W).where(W.c.id == wid).values(**diff))
    await _write_zones(conn, wid, c["zones"])
    pin_change = None
    if c["pins"] is not None:
        removed, added = current_pins - set(c["pins"]), set(c["pins"]) - current_pins
        if removed:
            await conn.execute(delete(T.service_area_pincodes).where(and_(T.service_area_pincodes.c.warehouse_id == wid, T.service_area_pincodes.c.pincode.in_(list(removed)))))
        for pin in sorted(added):
            await conn.execute(insert(T.service_area_pincodes).values(pincode=pin, warehouse_id=wid))
        pin_change = {"added": sorted(added), "removed": sorted(removed)} if (added or removed) else None
    await write_audit(conn, ctx, action="warehouse.update", entity_type="warehouse", entity_id=wid, warehouse_id=wid, before={k: row[k] for k in diff},
                      after={**diff, **({"servicePincodes": pin_change} if pin_change else {}), **({"zonesTouched": len(c["zones"])} if c["zones"] else {})})
    return to_gql((await conn.execute(select(W).where(W.c.id == wid))).mappings().one())


# ----------------------------------------------------------------------------------------------------------------- policy
async def list_policies(ctx: RequestContext, *, warehouseId: str | None) -> list[dict[str, Any]]:
    p, conn = ctx.principal, ctx.tx
    WP = T.warehouse_policies
    q = select(WP).join(W, W.c.id == WP.c.warehouse_id)
    if warehouseId:
        wid = parse_uuid(warehouseId, "warehouseId")
        if not p.can_see_warehouse(wid):
            raise DomainError("NOT_FOUND")
        q = q.where(WP.c.warehouse_id == wid)
    elif p.warehouse_ids is not None:
        q = q.where(WP.c.warehouse_id.in_(list(p.warehouse_ids)) if p.warehouse_ids else False)
    rows = (await conn.execute(q.order_by(W.c.name, W.c.id))).mappings().all()
    return [to_gql(r) for r in rows]


async def update_policy(ctx: RequestContext, *, warehouseId: str, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    WP = T.warehouse_policies
    wid = parse_uuid(warehouseId, "warehouseId")
    row = (await conn.execute(select(WP).where(WP.c.warehouse_id == wid).with_for_update())).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")
    require_warehouse(p, wid)
    if row["version"] != input["expectedVersion"]:
        raise DomainError("VERSION_CONFLICT")
    pr = Problems()
    timeout = pr.integer(input.get("reservationTimeoutMinutes"), "input.reservationTimeoutMinutes", 1, 1440)
    near = pr.integer(input.get("nearExpiryDays"), "input.nearExpiryDays", 0, 730)
    shelf = pr.integer(input.get("minReceiptShelfLifeDays"), "input.minReceiptShelfLifeDays", 0, 1095)
    partial = input.get("allowPartialFulfilment")
    if timeout is None and near is None and shelf is None and partial is None:
        pr.add("input", "EMPTY", "Give at least one policy value to change.")
    pr.raise_if_any()
    values = {k: v for k, v in (("reservation_timeout_minutes", timeout), ("near_expiry_days", near), ("min_receipt_shelf_life_days", shelf), ("allow_partial_fulfilment", partial)) if v is not None}
    diff = {k: v for k, v in values.items() if row[k] != v}
    if diff:
        await conn.execute(update(WP).where(WP.c.id == row["id"]).values(**diff))
        await write_audit(conn, ctx, action="warehouse.policy_update", entity_type="warehouse_policy", entity_id=row["id"], warehouse_id=wid,
                          before={k: row[k] for k in diff}, after=diff)
    return to_gql((await conn.execute(select(WP).where(WP.c.id == row["id"]))).mappings().one())
