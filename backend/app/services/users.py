"""Staff user administration, scope assignment, profile and permission catalogue (FR-IAM-05..08, FR-IAM-10)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import and_, delete, exists, func, insert, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncConnection

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import auth, otp
from app.services.audit import emit_event, write_audit, write_security_event
from app.services.pagination import paginate
from app.services.policy import Principal, effective_scope, require_warehouse

STAFF_ROLES = ("SUPER_ADMIN", "ADMIN", "WAREHOUSE", "DELIVERY")
ADMIN_MANAGEABLE = ("WAREHOUSE", "DELIVERY")
SCOPED_ROLES = ("ADMIN", "WAREHOUSE", "DELIVERY")


# ------------------------------------------------------------------------------------------------------------- records
async def _role_record(conn: AsyncConnection, role_id: uuid.UUID) -> dict[str, Any]:
    r = (await conn.execute(select(T.roles).where(T.roles.c.id == role_id))).mappings().one()
    return to_gql(r)


async def user_record(conn: AsyncConnection, row) -> dict[str, Any]:
    return to_gql(row, drop=("password_hash",), role=await _role_record(conn, row["role_id"]))


def _norm_email(v: str | None) -> str | None:
    return v.strip().lower() if v and v.strip() else None


def _norm_phone(v: str | None) -> str | None:
    return "".join(ch for ch in v if ch not in " -()") if v and v.strip() else None


def _duplicate(exc: IntegrityError) -> DomainError:
    text = str(exc.orig)
    which = "email" if "email" in text else "phone" if "phone" in text else "value"
    return DomainError("DUPLICATE", fields=[field_error(which, "DUPLICATE", f"A user with this {which} already exists.")])


async def _get_user(conn: AsyncConnection, user_id: uuid.UUID, *, for_update: bool = False):
    q = select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id)).where(T.users.c.id == user_id)
    if for_update:
        q = q.with_for_update(of=T.users)
    return (await conn.execute(q)).mappings().first()


def _overlap_clause(p: Principal):
    """SQL: the user has an active assignment that reaches at least one of the caller's warehouses (ADMIN scope for user administration)."""
    a = T.user_scope_assignments
    wh = list(p.warehouse_ids or [])
    branch_of_my_wh = select(T.warehouses.c.branch_id).where(T.warehouses.c.id.in_(wh))
    return exists().where(and_(a.c.user_id == T.users.c.id, a.c.is_active.is_(True),
                               or_(and_(a.c.scope_type == "WAREHOUSE", a.c.warehouse_id.in_(wh)),
                                   and_(a.c.scope_type == "BRANCH", a.c.branch_id.in_(branch_of_my_wh)))))


async def _require_manageable_target(conn: AsyncConnection, p: Principal, target) -> None:
    """Writes on a staff user: SUPER_ADMIN anything; ADMIN only WAREHOUSE or DELIVERY users that overlap the ADMIN's own scope."""
    if target is None:
        raise DomainError("NOT_FOUND")
    if p.role == "SUPER_ADMIN":
        return
    if target["role_code"] not in ADMIN_MANAGEABLE:
        raise DomainError("FORBIDDEN")
    twh, _ = await effective_scope(conn, target["id"])
    if not (twh & (p.warehouse_ids or frozenset())):
        raise DomainError("SCOPE_VIOLATION")


# ------------------------------------------------------------------------------------------------------------- scopes
async def _validate_scopes(conn: AsyncConnection, p: Principal, scopes: list[dict]) -> list[tuple[str, uuid.UUID | None, uuid.UUID | None]]:
    out: list[tuple[str, uuid.UUID | None, uuid.UUID | None]] = []
    for i, s in enumerate(scopes):
        st, b, w = s["scopeType"], s.get("branchId"), s.get("warehouseId")
        b, w = (uuid.UUID(str(b)) if b else None), (uuid.UUID(str(w)) if w else None)
        path = f"scopes[{i}]"
        if st == "WAREHOUSE" and (w is None or b is not None) or st == "BRANCH" and (b is None or w is not None):
            raise DomainError("VALIDATION_FAILED", fields=[field_error(path, "TARGET", "A WAREHOUSE scope needs only warehouseId; a BRANCH scope needs only branchId.")])
        if st == "WAREHOUSE":
            row = (await conn.execute(select(T.warehouses.c.status).where(T.warehouses.c.id == w))).scalar_one_or_none()
            if row != "ACTIVE":
                raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.warehouseId", "NOT_ACTIVE", "The warehouse does not exist or is not active.")])
            require_warehouse(p, w)
        else:
            row = (await conn.execute(select(T.branches.c.status).where(T.branches.c.id == b))).scalar_one_or_none()
            if row != "ACTIVE":
                raise DomainError("VALIDATION_FAILED", fields=[field_error(f"{path}.branchId", "NOT_ACTIVE", "The branch does not exist or is not active.")])
            if p.warehouse_ids is not None and b not in p.branch_ids:
                raise DomainError("SCOPE_VIOLATION")
        out.append((st, b, w))
    if len(set(out)) != len(out):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("scopes", "DUPLICATE", "A scope is listed more than once.")])
    return out


async def _apply_scopes(conn: AsyncConnection, ctx: RequestContext, user_id: uuid.UUID, wanted: list[tuple[str, uuid.UUID | None, uuid.UUID | None]]) -> None:
    """Replace the caller-manageable part of the user's scope set with `wanted` (SUPER_ADMIN manages all, ADMIN only inside own scope)."""
    p = ctx.principal
    a = T.user_scope_assignments
    existing = (await conn.execute(select(a).where(and_(a.c.user_id == user_id, a.c.is_active.is_(True))).with_for_update())).mappings().all()

    def manageable(r) -> bool:
        if p.warehouse_ids is None:
            return True
        return (r["scope_type"] == "WAREHOUSE" and r["warehouse_id"] in p.warehouse_ids) or (r["scope_type"] == "BRANCH" and r["branch_id"] in p.branch_ids)

    have = {(r["scope_type"], r["branch_id"], r["warehouse_id"]): r for r in existing}
    for key, r in have.items():
        if key not in wanted and manageable(r):
            await conn.execute(update(a).where(a.c.id == r["id"]).values(is_active=False))
    for key in wanted:
        if key not in have:
            await conn.execute(insert(a).values(user_id=user_id, scope_type=key[0], branch_id=key[1], warehouse_id=key[2], is_active=True, assigned_by=p.user_id))


async def _scope_json(conn: AsyncConnection, user_id: uuid.UUID) -> list[dict[str, Any]]:
    a = T.user_scope_assignments
    rows = (await conn.execute(select(a.c.scope_type, a.c.branch_id, a.c.warehouse_id).where(and_(a.c.user_id == user_id, a.c.is_active.is_(True)))
                               .order_by(a.c.scope_type, a.c.branch_id, a.c.warehouse_id))).mappings().all()
    return [{"scopeType": r["scope_type"], "branchId": r["branch_id"], "warehouseId": r["warehouse_id"]} for r in rows]


async def _scope_records(conn: AsyncConnection, user_id: uuid.UUID) -> list[dict[str, Any]]:
    a = T.user_scope_assignments
    rows = (await conn.execute(select(a).where(and_(a.c.user_id == user_id, a.c.is_active.is_(True))).order_by(a.c.scope_type, a.c.created_at, a.c.id))).mappings().all()
    return [to_gql(r) for r in rows]


# -------------------------------------------------------------------------------------------------------------- queries
async def list_users(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(T.users, T.roles.c.code.label("role_code")).select_from(T.users.join(T.roles, T.roles.c.id == T.users.c.role_id)).where(T.roles.c.code.in_(STAFF_ROLES))
    if p.role != "SUPER_ADMIN":
        q = q.where(_overlap_clause(p)) if p.warehouse_ids else q.where(False)
    if f.get("ids"):
        q = q.where(T.users.c.id.in_([uuid.UUID(str(i)) for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(T.users.c.status.in_(f["statuses"]))
    if f.get("search"):
        like = f"%{f['search'].strip().lower()}%"
        q = q.where(or_(func.lower(T.users.c.display_name).like(like), func.lower(T.users.c.email).like(like), T.users.c.phone.like(like)))
    if f.get("warehouseId"):
        w = uuid.UUID(str(f["warehouseId"]))
        require_warehouse(p, w, read=True)
        a = T.user_scope_assignments
        q = q.where(exists().where(and_(a.c.user_id == T.users.c.id, a.c.is_active.is_(True), or_(
            and_(a.c.scope_type == "WAREHOUSE", a.c.warehouse_id == w),
            and_(a.c.scope_type == "BRANCH", a.c.branch_id == select(T.warehouses.c.branch_id).where(T.warehouses.c.id == w).scalar_subquery())))))
    page = await paginate(ctx.tx, q, [T.users.c.display_name, T.users.c.id], lambda r: to_gql(r, drop=("password_hash",)), first=first, after=after)
    roles = {}
    for n in page["nodes"]:
        rid = n["roleId"]
        roles[rid] = roles.get(rid) or await _role_record(ctx.tx, rid)
        n["role"] = roles[rid]
    return page


async def permission_catalogue(ctx: RequestContext) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    user = await _get_user(conn, p.user_id)
    perms = (await conn.execute(
        select(T.permissions, T.role_permissions.c.scope_rule).select_from(T.role_permissions.join(T.permissions, T.permissions.c.id == T.role_permissions.c.permission_id))
        .where(T.role_permissions.c.role_id == user["role_id"]).order_by(T.permissions.c.code))).mappings().all()
    groups = (await conn.execute(
        select(T.permission_groups).select_from(T.user_permission_groups.join(T.permission_groups, T.permission_groups.c.id == T.user_permission_groups.c.group_id))
        .where(T.user_permission_groups.c.user_id == p.user_id).order_by(T.permission_groups.c.code))).mappings().all()
    return {"userId": p.user_id, "role": p.role, "shopId": p.shop_id,
            "permissions": [{"permission": to_gql({k: v for k, v in r.items() if k != "scope_rule"}), "scopeRule": r["scope_rule"]} for r in perms],
            "scopes": await _scope_records(conn, p.user_id), "groups": [to_gql(g) for g in groups]}


async def list_warehouses(ctx: RequestContext, *, filter: dict | None, first: int | None, after: str | None) -> dict[str, Any]:
    p, f = ctx.principal, filter or {}
    q = select(T.warehouses)
    pred = None if p.warehouse_ids is None else (T.warehouses.c.id.in_(list(p.warehouse_ids)) if p.warehouse_ids else None)
    if p.warehouse_ids is not None:
        q = q.where(pred) if pred is not None else q.where(False)
    if f.get("ids"):
        q = q.where(T.warehouses.c.id.in_([uuid.UUID(str(i)) for i in f["ids"]]))
    if f.get("statuses"):
        q = q.where(T.warehouses.c.status.in_(f["statuses"]))
    if f.get("search"):
        like = f"%{f['search'].strip().lower()}%"
        q = q.where(or_(func.lower(T.warehouses.c.name).like(like), func.lower(T.warehouses.c.code).like(like)))
    return await paginate(ctx.tx, q, [T.warehouses.c.name, T.warehouses.c.id], lambda r: to_gql(r), first=first, after=after)


async def scope_policy(ctx: RequestContext) -> dict[str, Any]:
    p = ctx.principal
    q = select(T.warehouses).where(T.warehouses.c.status == "ACTIVE")
    if p.warehouse_ids is not None:
        q = q.where(T.warehouses.c.id.in_(list(p.warehouse_ids))) if p.warehouse_ids else q.where(False)
    rows = (await conn_rows(ctx, q))
    return {"warehouses": [to_gql(r) for r in rows], "branchIds": sorted(p.branch_ids, key=str), "activeWarehouseId": None}


async def conn_rows(ctx: RequestContext, q):
    return (await ctx.tx.execute(q.order_by(T.warehouses.c.name, T.warehouses.c.id))).mappings().all()


# ------------------------------------------------------------------------------------------------------------ mutations
async def create_user(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    role = input["roleCode"]
    if role == "SHOPKEEPER":
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.roleCode", "NOT_STAFF", "Shop users register or are invited through onboarding.")])
    if p.role == "ADMIN" and role not in ADMIN_MANAGEABLE:
        raise DomainError("SEPARATION_OF_DUTIES", "An ADMIN can create only WAREHOUSE and DELIVERY users.")
    email, phone = _norm_email(input.get("email")), _norm_phone(input.get("phone"))
    if not email and not phone:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.email", "CONTACT_REQUIRED", "Give an email or a phone number.")])
    if not input["displayName"].strip():
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.displayName", "REQUIRED", "displayName is required.")])
    scopes = input.get("scopes") or []
    if role in ("WAREHOUSE", "DELIVERY") and not scopes:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.scopes", "REQUIRED", f"A {role} user needs at least one scope.")])
    if role == "SUPER_ADMIN" and scopes:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.scopes", "NOT_ALLOWED", "SUPER_ADMIN has no scope assignments.")])
    wanted = await _validate_scopes(conn, p, scopes)
    role_id = (await conn.execute(select(T.roles.c.id).where(T.roles.c.code == role))).scalar_one()
    group_ids = [uuid.UUID(str(g)) for g in (input.get("permissionGroupIds") or [])]
    if group_ids:
        ok = (await conn.execute(select(func.count()).select_from(T.permission_groups).where(and_(T.permission_groups.c.id.in_(group_ids), T.permission_groups.c.role_id == role_id)))).scalar_one()
        if ok != len(set(group_ids)):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.permissionGroupIds", "ROLE_MISMATCH", "Each group must belong to the user's role.")])
    try:
        uid = (await conn.execute(insert(T.users).values(role_id=role_id, email=email, phone=phone, display_name=input["displayName"].strip(), status="INVITED",
                                                         must_change_password=True).returning(T.users.c.id))).scalar_one()
    except IntegrityError as exc:
        raise _duplicate(exc) from exc
    for g in set(group_ids):
        await conn.execute(insert(T.user_permission_groups).values(user_id=uid, group_id=g))
    await _apply_scopes(conn, ctx, uid, wanted)
    row = await _get_user(conn, uid)
    scope_wh = sorted({w for _, _, w in wanted if w}, key=str)
    await write_audit(conn, ctx, action="user.create", entity_type="user", entity_id=uid, after={"role": role, "email": email, "phone": phone, "displayName": input["displayName"],
                                                                                              "scopes": await _scope_json(conn, uid)}, warehouse_id=scope_wh[0] if scope_wh else None)
    await emit_event(conn, ctx, aggregate_type="user", aggregate_id=uid, event_type="UserCreated", data={"userId": uid, "roleCode": role, "createdBy": p.user_id})
    return await user_record(conn, row)


async def update_user(ctx: RequestContext, *, id: uuid.UUID, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    if id == p.user_id:
        raise DomainError("SELF_ACTION_FORBIDDEN", "Use updateMyProfile for your own account.")
    target = await _get_user(conn, id, for_update=True)
    await _require_manageable_target(conn, p, target)
    values: dict[str, Any] = {}
    new_role = input.get("roleCode")
    if new_role and new_role != target["role_code"]:
        if p.role != "SUPER_ADMIN":
            raise DomainError("FORBIDDEN")
        if new_role == "SHOPKEEPER" or target["role_code"] == "SHOPKEEPER":
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.roleCode", "NOT_STAFF", "Shop and staff roles cannot be converted.")])
        values["role_id"] = (await conn.execute(select(T.roles.c.id).where(T.roles.c.code == new_role))).scalar_one()
    if input.get("displayName") is not None:
        if not input["displayName"].strip():
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.displayName", "REQUIRED", "displayName cannot be empty.")])
        values["display_name"] = input["displayName"].strip()
    if "email" in input:
        values["email"] = _norm_email(input["email"])
    if "phone" in input:
        values["phone"] = _norm_phone(input["phone"])
    after_email = values.get("email", target["email"])
    after_phone = values.get("phone", target["phone"])
    if not after_email and not after_phone:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.email", "CONTACT_REQUIRED", "A user needs an email or a phone number.")])
    before = {"role": target["role_code"], "email": target["email"], "phone": target["phone"], "displayName": target["display_name"]}
    try:
        updated = (await conn.execute(update(T.users).where(and_(T.users.c.id == id, T.users.c.version == input["expectedVersion"])).values(**values)
                                      .returning(T.users.c.id))).scalar_one_or_none() if values else (id if target["version"] == input["expectedVersion"] else None)
    except IntegrityError as exc:
        raise _duplicate(exc) from exc
    if updated is None:
        raise DomainError("VERSION_CONFLICT")
    if input.get("permissionGroupIds") is not None:
        rid = values.get("role_id", target["role_id"])
        gids = {uuid.UUID(str(g)) for g in input["permissionGroupIds"]}
        if gids:
            ok = (await conn.execute(select(func.count()).select_from(T.permission_groups).where(and_(T.permission_groups.c.id.in_(list(gids)), T.permission_groups.c.role_id == rid)))).scalar_one()
            if ok != len(gids):
                raise DomainError("VALIDATION_FAILED", fields=[field_error("input.permissionGroupIds", "ROLE_MISMATCH", "Each group must belong to the user's role.")])
        await conn.execute(T.user_permission_groups.delete().where(T.user_permission_groups.c.user_id == id))
        for g in gids:
            await conn.execute(insert(T.user_permission_groups).values(user_id=id, group_id=g))
    row = await _get_user(conn, id)
    if "role_id" in values:
        await auth.revoke_user_sessions(conn, ctx, id, reason="ROLE_CHANGED")
        await write_security_event(conn, ctx, event_type="ROLE_CHANGE", user_id=id, detail={"from": target["role_code"], "to": new_role})
    await write_audit(conn, ctx, action="user.update", entity_type="user", entity_id=id, before=before,
                      after={"role": row["role_code"], "email": row["email"], "phone": row["phone"], "displayName": row["display_name"]})
    return await user_record(conn, row)


async def deactivate_user(ctx: RequestContext, *, id: uuid.UUID, reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    if id == p.user_id:
        raise DomainError("SELF_ACTION_FORBIDDEN")
    if not reason or not reason.strip():
        raise DomainError("VALIDATION_FAILED", fields=[field_error("reason", "REQUIRED", "A reason is required.")])
    target = await _get_user(conn, id, for_update=True)
    await _require_manageable_target(conn, p, target)
    if target["status"] == "DEACTIVATED":
        return await user_record(conn, target)  # natural idempotency: already in the requested state
    await conn.execute(update(T.users).where(T.users.c.id == id).values(status="DEACTIVATED"))
    await auth.revoke_user_sessions(conn, ctx, id, reason="USER_DEACTIVATED")
    row = await _get_user(conn, id)
    await write_audit(conn, ctx, action="user.deactivate", entity_type="user", entity_id=id, before={"status": target["status"]}, after={"status": "DEACTIVATED"}, reason=reason.strip())
    await emit_event(conn, ctx, aggregate_type="user", aggregate_id=id, event_type="UserDeactivated", data={"userId": id, "reason": reason.strip()})
    return await user_record(conn, row)


async def assign_user_scope(ctx: RequestContext, *, user_id: uuid.UUID, scopes: list[dict]) -> list[dict[str, Any]]:
    p, conn = ctx.principal, ctx.tx
    if user_id == p.user_id:
        raise DomainError("SELF_ACTION_FORBIDDEN")
    target = await _get_user(conn, user_id, for_update=True)
    await _require_manageable_target(conn, p, target)
    if target["role_code"] not in SCOPED_ROLES:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("userId", "NO_SCOPE_FOR_ROLE", f"{target['role_code']} users do not carry scope assignments.")])
    wanted = await _validate_scopes(conn, p, scopes)
    before = await _scope_json(conn, user_id)
    await _apply_scopes(conn, ctx, user_id, wanted)
    after = await _scope_json(conn, user_id)
    if target["role_code"] in ("WAREHOUSE", "DELIVERY") and not after:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("scopes", "REQUIRED", f"A {target['role_code']} user keeps at least one scope.")])
    await write_security_event(conn, ctx, event_type="SCOPE_CHANGE", user_id=user_id, detail={"before": before, "after": after})
    await write_audit(conn, ctx, action="user.assign_scope", entity_type="user", entity_id=user_id, before={"scopes": before}, after={"scopes": after})
    await emit_event(conn, ctx, aggregate_type="user", aggregate_id=user_id, event_type="UserScopeChanged", data={"userId": user_id, "scopes": after})
    return await _scope_records(conn, user_id)


async def update_my_profile(ctx: RequestContext, *, input: dict) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    target = await _get_user(conn, p.user_id, for_update=True)
    values: dict[str, Any] = {}
    if input.get("displayName") is not None:
        if not input["displayName"].strip():
            raise DomainError("VALIDATION_FAILED", fields=[field_error("input.displayName", "REQUIRED", "displayName cannot be empty.")])
        values["display_name"] = input["displayName"].strip()
    if "email" in input:
        values["email"] = _norm_email(input["email"])
    if "phone" in input:
        values["phone"] = _norm_phone(input["phone"])
    if input.get("locale"):
        values["locale"] = input["locale"]
    if not values.get("email", target["email"]) and not values.get("phone", target["phone"]):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.email", "CONTACT_REQUIRED", "You need an email or a phone number.")])
    try:
        ok = (await conn.execute(update(T.users).where(and_(T.users.c.id == p.user_id, T.users.c.version == input["expectedVersion"])).values(**values)
                                 .returning(T.users.c.id))).scalar_one_or_none() if values else (p.user_id if target["version"] == input["expectedVersion"] else None)
    except IntegrityError as exc:
        raise _duplicate(exc) from exc
    if ok is None:
        raise DomainError("VERSION_CONFLICT")
    row = await _get_user(conn, p.user_id)
    await write_audit(conn, ctx, action="user.update_profile", entity_type="user", entity_id=p.user_id,
                      before={"email": target["email"], "phone": target["phone"], "displayName": target["display_name"], "locale": target["locale"]},
                      after={"email": row["email"], "phone": row["phone"], "displayName": row["display_name"], "locale": row["locale"]})
    return await user_record(conn, row)


# ---------------------------------------------------------------------------------------------------- roles & shop team
async def _role_with_permissions_record(conn: AsyncConnection, role_row) -> dict[str, Any]:
    rid = role_row["id"]
    perms = (await conn.execute(
        select(T.permissions, T.role_permissions.c.scope_rule)
        .select_from(T.role_permissions.join(T.permissions, T.permissions.c.id == T.role_permissions.c.permission_id))
        .where(T.role_permissions.c.role_id == rid)
        .order_by(T.permissions.c.code)
    )).mappings().all()
    groups = (await conn.execute(
        select(T.permission_groups).where(T.permission_groups.c.role_id == rid).order_by(T.permission_groups.c.code)
    )).mappings().all()
    return {
        "role": to_gql(role_row),
        "permissions": [{"permission": to_gql(r, drop=("scope_rule",)), "scopeRule": r["scope_rule"]} for r in perms],
        "groups": [to_gql(g) for g in groups],
    }


async def roles_with_permissions(ctx: RequestContext) -> list[dict[str, Any]]:
    conn = ctx.tx
    roles = (await conn.execute(select(T.roles).order_by(T.roles.c.code))).mappings().all()
    perms = (await conn.execute(
        select(T.permissions, T.role_permissions.c.role_id, T.role_permissions.c.scope_rule)
        .select_from(T.role_permissions.join(T.permissions, T.permissions.c.id == T.role_permissions.c.permission_id))
        .order_by(T.permissions.c.code)
    )).mappings().all()
    groups = (await conn.execute(select(T.permission_groups).order_by(T.permission_groups.c.code))).mappings().all()

    perms_by_role: dict[uuid.UUID, list[dict[str, Any]]] = {}
    for pr in perms:
        perms_by_role.setdefault(pr["role_id"], []).append({
            "permission": to_gql(pr, drop=("role_id", "scope_rule")),
            "scopeRule": pr["scope_rule"],
        })
    groups_by_role: dict[uuid.UUID, list[dict[str, Any]]] = {}
    for gr in groups:
        groups_by_role.setdefault(gr["role_id"], []).append(to_gql(gr))

    return [
        {"role": to_gql(r), "permissions": perms_by_role.get(r["id"], []), "groups": groups_by_role.get(r["id"], [])}
        for r in roles
    ]


async def update_role_permissions(ctx: RequestContext, *, role_id: uuid.UUID, grants: list[dict[str, Any]], reason: str) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    if not reason or not reason.strip():
        raise DomainError("VALIDATION_FAILED", fields=[field_error("reason", "REQUIRED", "A reason is required.")])
    role_row = (await conn.execute(select(T.roles).where(T.roles.c.id == role_id).with_for_update())).mappings().first()
    if role_row is None:
        raise DomainError("NOT_FOUND")

    wanted: dict[uuid.UUID, str] = {}
    for i, g in enumerate(grants):
        try:
            pid = uuid.UUID(str(g["permissionId"]))
        except ValueError as exc:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"grants[{i}].permissionId", "INVALID_ID", "Not a valid identifier.")]) from exc
        if pid in wanted:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"grants[{i}].permissionId", "DUPLICATE", "Duplicate permission in grants.")])
        wanted[pid] = str(g["scopeRule"])

    if wanted:
        found = (await conn.execute(select(func.count()).select_from(T.permissions).where(T.permissions.c.id.in_(list(wanted))))).scalar_one()
        if found != len(wanted):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("grants", "UNKNOWN_PERMISSION", "One or more permissions do not exist.")])

    rp = T.role_permissions
    existing_rows = (await conn.execute(select(rp).where(rp.c.role_id == role_id).with_for_update())).mappings().all()
    existing = {r["permission_id"]: r["scope_rule"] for r in existing_rows}

    if existing != wanted:
        removed_ids = set(existing) - set(wanted)
        if removed_ids:
            await conn.execute(delete(rp).where(and_(rp.c.role_id == role_id, rp.c.permission_id.in_(list(removed_ids)))))
        added_ids = set(wanted) - set(existing)
        for pid in added_ids:
            await conn.execute(insert(rp).values(role_id=role_id, permission_id=pid, scope_rule=wanted[pid]))
        for pid in set(wanted) & set(existing):
            if wanted[pid] != existing[pid]:
                await conn.execute(update(rp).where(and_(rp.c.role_id == role_id, rp.c.permission_id == pid)).values(scope_rule=wanted[pid]))

        await write_audit(
            conn, ctx, action="role.update_permissions", entity_type="role", entity_id=role_id,
            before={"grants": [{"permissionId": str(k), "scopeRule": v} for k, v in sorted(existing.items(), key=lambda x: str(x[0]))]},
            after={"grants": [{"permissionId": str(k), "scopeRule": v} for k, v in sorted(wanted.items(), key=lambda x: str(x[0]))]},
            reason=reason.strip(),
        )
        await emit_event(
            conn, ctx, aggregate_type="role", aggregate_id=role_id, event_type="RolePermissionsChanged",
            data={"roleId": role_id, "changedBy": p.user_id, "addedCount": len(added_ids), "removedCount": len(removed_ids)},
        )

    return await _role_with_permissions_record(conn, role_row)


def _shop_member_record(row) -> dict[str, Any]:
    return to_gql(row, id=f"{row['shop_id']}:{row['user_id']}")


async def shop_team_members(ctx: RequestContext) -> list[dict[str, Any]]:
    p, conn = ctx.principal, ctx.tx
    sm = T.shop_members
    if p.role == "SHOPKEEPER":
        if not p.shop_ids:
            return []
        q = select(sm).where(sm.c.shop_id.in_(list(p.shop_ids)))
    else:
        if not p.warehouse_ids:
            return []
        q = (
            select(sm)
            .select_from(sm.join(T.shops, T.shops.c.id == sm.c.shop_id))
            .where(T.shops.c.home_warehouse_id.in_(list(p.warehouse_ids)))
        )
    rows = (await conn.execute(q.order_by(sm.c.created_at, sm.c.user_id))).mappings().all()
    return [_shop_member_record(r) for r in rows]


async def _require_shop_owner(conn: AsyncConnection, user_id: uuid.UUID, shop_id: uuid.UUID | None) -> uuid.UUID:
    if shop_id is None:
        raise DomainError("FORBIDDEN")
    owner = (await conn.execute(
        select(T.shop_members.c.user_id).where(and_(
            T.shop_members.c.shop_id == shop_id,
            T.shop_members.c.user_id == user_id,
            T.shop_members.c.member_role == "OWNER",
            T.shop_members.c.status == "ACTIVE",
        ))
    )).first()
    if owner is None:
        raise DomainError("FORBIDDEN", "Only the shop owner can manage team members.")
    return shop_id


async def invite_shop_member(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    shop_id = await _require_shop_owner(conn, p.user_id, p.shop_id)
    display_name = str(input.get("displayName") or "").strip()
    if not display_name:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.displayName", "REQUIRED", "displayName is required.")])
    email = _norm_email(input.get("email"))
    phone = _norm_phone(input.get("phone"))
    if not email and not phone:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.email", "CONTACT_REQUIRED", "Give an email or a phone number.")])

    role_id = (await conn.execute(select(T.roles.c.id).where(T.roles.c.code == "SHOPKEEPER"))).scalar_one()
    try:
        uid = (await conn.execute(
            insert(T.users).values(role_id=role_id, email=email, phone=phone, display_name=display_name, status="INVITED", must_change_password=True)
            .returning(T.users.c.id)
        )).scalar_one()
    except IntegrityError as exc:
        raise _duplicate(exc) from exc

    member_row = (await conn.execute(
        insert(T.shop_members).values(shop_id=shop_id, user_id=uid, member_role="STAFF", status="ACTIVE").returning(T.shop_members)
    )).mappings().one()

    if phone and ctx.otp_delivery is not None:
        await otp.issue(ctx, user_id=uid, purpose="LOGIN", destination=phone, shop_id=shop_id)

    await write_audit(
        conn, ctx, action="shop_member.invite", entity_type="shop_member", entity_id=uid, shop_id=shop_id,
        after={"displayName": display_name, "email": email, "phone": phone, "memberRole": "STAFF"},
    )
    await emit_event(conn, ctx, aggregate_type="user", aggregate_id=uid, event_type="UserCreated", data={"userId": uid, "roleCode": "SHOPKEEPER", "createdBy": p.user_id})
    return _shop_member_record(member_row)


async def remove_shop_member(ctx: RequestContext, *, user_id: uuid.UUID) -> bool:
    p, conn = ctx.principal, ctx.tx
    shop_id = await _require_shop_owner(conn, p.user_id, p.shop_id)
    if user_id == p.user_id:
        raise DomainError("SELF_ACTION_FORBIDDEN", "Shop owner cannot remove themselves.")

    sm = T.shop_members
    row = (await conn.execute(select(sm).where(and_(sm.c.shop_id == shop_id, sm.c.user_id == user_id)).with_for_update())).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")
    if row["member_role"] == "OWNER":
        raise DomainError("FORBIDDEN", "Cannot remove the shop owner.")
    if row["status"] == "REMOVED":
        return True

    await conn.execute(update(sm).where(and_(sm.c.shop_id == shop_id, sm.c.user_id == user_id)).values(status="REMOVED", updated_at=datetime.now(timezone.utc), version=row["version"] + 1))
    await auth.revoke_user_sessions(conn, ctx, user_id, reason="SHOP_MEMBER_REMOVED")
    await write_audit(
        conn, ctx, action="shop_member.remove", entity_type="shop_member", entity_id=user_id, shop_id=shop_id,
        before={"status": row["status"]}, after={"status": "REMOVED"},
    )
    return True


async def update_my_preferences(ctx: RequestContext, *, theme: str | None = None, settings: Any = None) -> dict[str, Any]:
    p, conn = ctx.principal, ctx.tx
    up = T.user_preferences
    existing = (await conn.execute(select(up).where(up.c.user_id == p.user_id).with_for_update())).mappings().first()
    if existing is None:
        row = (await conn.execute(
            insert(up).values(
                user_id=p.user_id,
                theme=theme or "system",
                settings=settings if settings is not None else {},
            ).returning(up)
        )).mappings().one()
    else:
        values: dict[str, Any] = {"updated_at": datetime.now(timezone.utc), "version": existing["version"] + 1}
        if theme is not None:
            values["theme"] = theme
        if settings is not None:
            values["settings"] = settings
        row = (await conn.execute(update(up).where(up.c.user_id == p.user_id).values(**values).returning(up))).mappings().one()
    return to_gql(row, id=row["user_id"])


_ = datetime, timezone  # kept for callers that import time helpers from here
