"""In-app notifications inbox and support tickets (FR-COM-01, FR-COM-03)."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import and_, delete, insert, or_, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.core.security import sha256_hex
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services.audit import emit_event, write_audit
from app.services.numbering import next_number
from app.services.pagination import paginate
from app.services.policy import ROLES, require_warehouse
from app.services.shops import parse_uuid
from app.services.validate import Problems, like_pattern, search_term

NF, NP, ND, PD = T.notifications, T.notification_preferences, T.notification_deliveries, T.push_devices
ST, STM = T.support_tickets, T.support_ticket_messages
ANN, ANNA, PE = T.announcements, T.announcement_audiences, T.partner_enquiries


async def list_notifications_inbox(ctx: RequestContext, *, unread_only: bool = False, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    conds = [NF.c.user_id == p.user_id]
    if unread_only:
        conds.append(NF.c.read_at.is_(None))
    q = select(NF).where(and_(*conds))
    return await paginate(conn, q, [NF.c.created_at, NF.c.id], to_gql, first=first, after=after, descending=True)


async def mark_notifications_read(ctx: RequestContext, *, ids: list[str] | None = None, all_items: bool = False) -> int:
    conn, p = ctx.tx, ctx.principal
    now = datetime.now(timezone.utc)
    conds = [NF.c.user_id == p.user_id, NF.c.read_at.is_(None)]
    if not all_items:
        if not ids:
            return 0
        parsed = [parse_uuid(i, "ids") for i in ids]
        conds.append(NF.c.id.in_(parsed))
    res = await conn.execute(update(NF).where(and_(*conds)).values(read_at=now, updated_at=now).returning(NF.c.id))
    return len(res.all())


async def list_support_tickets(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    conds = []
    if p.role not in ("SUPER_ADMIN", "ADMIN"):
        conds.append(ST.c.requester_user_id == p.user_id)
    f = filter or {}
    if f.get("statuses"):
        conds.append(ST.c.status.in_(f["statuses"]))
    q = select(ST).where(and_(*conds)) if conds else select(ST)
    return await paginate(conn, q, [ST.c.created_at, ST.c.id], to_gql, first=first, after=after, descending=True)


async def create_support_ticket(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    subject = str(input.get("subject", "")).strip()
    body = str(input.get("body", "")).strip()
    if not subject or not body:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.subject", "REQUIRED", "Subject and body are required.")])
    category = str(input.get("category", "GENERAL")).upper()
    priority = str(input.get("priority") or "NORMAL").upper()
    ticket_number = await next_number(conn, "TICKET", prefix="TKT/")
    shop_id = parse_uuid(input["shopId"], "input.shopId") if input.get("shopId") else None

    row = (await conn.execute(
        insert(ST)
        .values(
            ticket_number=ticket_number,
            requester_user_id=p.user_id,
            shop_id=shop_id,
            category=category,
            subject=subject,
            status="OPEN",
            priority=priority,
            related_entity_type=input.get("relatedEntityType"),
            related_entity_id=parse_uuid(input["relatedEntityId"], "input.relatedEntityId") if input.get("relatedEntityId") else None,
        )
        .returning(ST)
    )).mappings().one()

    await conn.execute(insert(STM).values(
        ticket_id=row["id"],
        author_user_id=p.user_id,
        body=body,
        is_internal=False,
        file_id=parse_uuid(input["fileId"], "input.fileId") if input.get("fileId") else None,
    ))
    await write_audit(conn, ctx, action="support_ticket.create", entity_type="support_ticket", entity_id=row["id"], shop_id=shop_id, after={"ticketNumber": ticket_number})
    return to_gql(row)


async def list_announcements(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    now = datetime.now(timezone.utc)
    conds = []
    f = filter or {}
    if p.role in ("SUPER_ADMIN", "ADMIN"):
        if f.get("statuses"):
            conds.append(ANN.c.status.in_(f["statuses"]))
        if p.get("warehouseId") if isinstance(p, dict) else f.get("warehouseId"):
            conds.append(ANN.c.warehouse_id == parse_uuid(f["warehouseId"], "filter.warehouseId"))
        if p.role == "ADMIN" and p.warehouse_ids is not None:
            conds.append(or_(ANN.c.warehouse_id.is_(None), ANN.c.warehouse_id.in_(list(p.warehouse_ids))))
        if term := search_term(f):
            pat = like_pattern(term)
            conds.append(or_(ANN.c.title.ilike(pat, escape="\\"), ANN.c.body.ilike(pat, escape="\\")))
        q = select(ANN).where(and_(*conds)) if conds else select(ANN)
    else:
        conds.extend([
            ANN.c.status == "PUBLISHED",
            or_(ANN.c.starts_at.is_(None), ANN.c.starts_at <= now),
            or_(ANN.c.ends_at.is_(None), ANN.c.ends_at >= now),
            T.roles.c.code == p.role,
        ])
        if p.warehouse_ids:
            conds.append(or_(ANN.c.warehouse_id.is_(None), ANN.c.warehouse_id.in_(list(p.warehouse_ids))))
        else:
            conds.append(ANN.c.warehouse_id.is_(None))
        if p.branch_ids:
            conds.append(or_(ANN.c.branch_id.is_(None), ANN.c.branch_id.in_(list(p.branch_ids))))
        else:
            conds.append(ANN.c.branch_id.is_(None))
        if term := search_term(f):
            pat = like_pattern(term)
            conds.append(or_(ANN.c.title.ilike(pat, escape="\\"), ANN.c.body.ilike(pat, escape="\\")))
        q = select(ANN).select_from(ANN.join(ANNA, ANNA.c.announcement_id == ANN.c.id).join(T.roles, T.roles.c.id == ANNA.c.role_id)).where(and_(*conds))
    return await paginate(conn, q, [ANN.c.created_at, ANN.c.id], to_gql, first=first, after=after, descending=True)


async def upsert_announcement(ctx: RequestContext, *, input: dict[str, Any]) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    pr = Problems()
    title = pr.text(input.get("title"), "input.title", required=True, maxlen=200)
    body = pr.text(input.get("body"), "input.body", required=True, maxlen=5000)
    status = str(input.get("status", "")).upper()
    if status not in ("DRAFT", "PUBLISHED", "EXPIRED"):
        pr.add("input.status", "INVALID", "Status must be DRAFT, PUBLISHED, or EXPIRED.")
    starts_at = pr.aware(input.get("startsAt"), "input.startsAt", required=False)
    ends_at = pr.aware(input.get("endsAt"), "input.endsAt", required=False)
    if starts_at and ends_at and ends_at <= starts_at:
        pr.add("input.endsAt", "DATE_ORDER", "End time must be after start time.")
    raw_roles = list(dict.fromkeys(str(r).upper() for r in (input.get("audienceRoles") or [])))
    if not raw_roles:
        pr.add("input.audienceRoles", "REQUIRED", "Select at least one audience role.")
    elif any(r not in ROLES for r in raw_roles):
        pr.add("input.audienceRoles", "INVALID", "Contains an unknown role code.")
    wid = parse_uuid(input["warehouseId"], "input.warehouseId") if input.get("warehouseId") else None
    bid = parse_uuid(input["branchId"], "input.branchId") if input.get("branchId") else None
    pr.raise_if_any()

    if wid is not None:
        require_warehouse(p, wid)
        if (await conn.execute(select(T.warehouses.c.id).where(T.warehouses.c.id == wid))).first() is None:
            raise DomainError("NOT_FOUND")
    if bid is not None:
        if p.role == "ADMIN" and p.branch_ids and bid not in p.branch_ids:
            raise DomainError("SCOPE_VIOLATION")
        if (await conn.execute(select(T.branches.c.id).where(T.branches.c.id == bid))).first() is None:
            raise DomainError("NOT_FOUND")

    role_rows = (await conn.execute(select(T.roles.c.id, T.roles.c.code).where(T.roles.c.code.in_(raw_roles)))).mappings().all()
    if len(role_rows) != len(raw_roles):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.audienceRoles", "INVALID", "Unknown role code.")])

    now = datetime.now(timezone.utc)
    if input.get("id"):
        ann_id = parse_uuid(input["id"], "input.id")
        existing = (await conn.execute(select(ANN).where(ANN.c.id == ann_id).with_for_update())).mappings().first()
        if existing is None:
            raise DomainError("NOT_FOUND")
        if existing["warehouse_id"] is not None and not p.can_see_warehouse(existing["warehouse_id"]):
            raise DomainError("SCOPE_VIOLATION")
        published_at = existing["published_at"] or (now if status == "PUBLISHED" else None)
        row = (await conn.execute(
            update(ANN).where(ANN.c.id == ann_id)
            .values(title=title, body=body, status=status, starts_at=starts_at, ends_at=ends_at, branch_id=bid, warehouse_id=wid,
                    published_at=published_at, updated_at=now, version=existing["version"] + 1)
            .returning(ANN)
        )).mappings().one()
        await conn.execute(delete(ANNA).where(ANNA.c.announcement_id == ann_id))
    else:
        row = (await conn.execute(
            insert(ANN)
            .values(title=title, body=body, status=status, starts_at=starts_at, ends_at=ends_at, branch_id=bid, warehouse_id=wid,
                    created_by=p.user_id, published_at=now if status == "PUBLISHED" else None)
            .returning(ANN)
        )).mappings().one()
        ann_id = row["id"]

    await conn.execute(insert(ANNA), [{"announcement_id": ann_id, "role_id": r["id"]} for r in role_rows])
    await write_audit(conn, ctx, action="announcement.upsert", entity_type="announcement", entity_id=ann_id, warehouse_id=wid,
                      after={"title": title, "status": status, "audienceRoles": raw_roles})
    if status == "PUBLISHED":
        await emit_event(conn, ctx, aggregate_type="announcement", aggregate_id=ann_id, event_type="AnnouncementPublished",
                         data={"announcementId": ann_id, "audienceRoles": raw_roles})
    return to_gql(row)


async def list_notification_deliveries(ctx: RequestContext, *, notificationId: str) -> list[dict[str, Any]]:
    nid = parse_uuid(notificationId, "notificationId")
    rows = (await ctx.tx.execute(select(ND).where(ND.c.notification_id == nid).order_by(ND.c.created_at, ND.c.id))).mappings().all()
    return [to_gql(r) for r in rows]


async def update_notification_preferences(ctx: RequestContext, *, preferences: list[dict[str, Any]]) -> list[dict[str, Any]]:
    conn, p = ctx.tx, ctx.principal
    now = datetime.now(timezone.utc)
    out = []
    for item in preferences:
        cat = str(item["category"]).upper()
        chan = str(item["channel"]).upper()
        enabled = bool(item["enabled"])
        existing = (await conn.execute(
            select(NP).where(NP.c.user_id == p.user_id, NP.c.category == cat, NP.c.channel == chan).with_for_update()
        )).mappings().first()
        if existing is None:
            row = (await conn.execute(
                insert(NP).values(user_id=p.user_id, category=cat, channel=chan, enabled=enabled).returning(NP)
            )).mappings().one()
        else:
            row = (await conn.execute(
                update(NP).where(NP.c.id == existing["id"])
                .values(enabled=enabled, updated_at=now, version=existing["version"] + 1).returning(NP)
            )).mappings().one()
        out.append(to_gql(row))
    return out


async def reply_to_ticket(ctx: RequestContext, *, ticketId: str, body: str, isInternal: bool = False, fileId: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    tid = parse_uuid(ticketId, "ticketId")
    ticket = (await conn.execute(select(ST).where(ST.c.id == tid).with_for_update())).mappings().first()
    if ticket is None:
        raise DomainError("NOT_FOUND")
    if p.role != "ADMIN":
        if ticket["requester_user_id"] != p.user_id:
            raise DomainError("NOT_FOUND")
        if isInternal:
            raise DomainError("FORBIDDEN", "Only admins may post internal notes.")
    pr = Problems()
    clean_body = pr.text(body, "body", required=True, maxlen=5000)
    fid = parse_uuid(fileId, "fileId") if fileId else None
    pr.raise_if_any()
    if fid is not None and (await conn.execute(select(T.files.c.id).where(T.files.c.id == fid))).first() is None:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("fileId", "NOT_FOUND", "Attachment file does not exist.")])

    msg = (await conn.execute(
        insert(STM).values(ticket_id=tid, author_user_id=p.user_id, body=clean_body, is_internal=bool(isInternal), file_id=fid).returning(STM)
    )).mappings().one()
    await conn.execute(update(ST).where(ST.c.id == tid).values(updated_at=datetime.now(timezone.utc), version=ticket["version"] + 1))
    await emit_event(conn, ctx, aggregate_type="support_ticket", aggregate_id=tid, event_type="TicketReplied",
                     data={"ticketId": tid, "authorUserId": p.user_id, "isInternal": bool(isInternal)})
    return to_gql(msg)


async def update_support_ticket(ctx: RequestContext, *, ticketId: str, status: str | None = None, priority: str | None = None, assignedTo: str | None = None) -> dict[str, Any]:
    conn = ctx.tx
    tid = parse_uuid(ticketId, "ticketId")
    ticket = (await conn.execute(select(ST).where(ST.c.id == tid).with_for_update())).mappings().first()
    if ticket is None:
        raise DomainError("NOT_FOUND")
    now = datetime.now(timezone.utc)
    vals: dict[str, Any] = {"updated_at": now, "version": ticket["version"] + 1}
    if status is not None:
        st_val = str(status).upper()
        if st_val not in ("OPEN", "IN_PROGRESS", "WAITING_ON_CUSTOMER", "RESOLVED", "CLOSED"):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("status", "INVALID", "Invalid ticket status.")])
        vals["status"] = st_val
        if st_val in ("RESOLVED", "CLOSED") and ticket["resolved_at"] is None:
            vals["resolved_at"] = now
    if priority is not None:
        pr_val = str(priority).upper()
        if pr_val not in ("LOW", "NORMAL", "HIGH", "URGENT"):
            raise DomainError("VALIDATION_FAILED", fields=[field_error("priority", "INVALID", "Invalid ticket priority.")])
        vals["priority"] = pr_val
    if assignedTo is not None:
        aid = parse_uuid(assignedTo, "assignedTo")
        if (await conn.execute(select(T.users.c.id).where(T.users.c.id == aid, T.users.c.status == "ACTIVE"))).first() is None:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("assignedTo", "NOT_FOUND", "Assignee user does not exist or is inactive.")])
        vals["assigned_to"] = aid

    updated = (await conn.execute(update(ST).where(ST.c.id == tid).values(**vals).returning(ST))).mappings().one()
    await write_audit(conn, ctx, action="support_ticket.update", entity_type="support_ticket", entity_id=tid,
                      before={"status": ticket["status"], "priority": ticket["priority"], "assignedTo": ticket["assigned_to"]},
                      after={"status": updated["status"], "priority": updated["priority"], "assignedTo": updated["assigned_to"]})
    return to_gql(updated)


async def register_push_device(ctx: RequestContext, *, platform: str, token: str) -> bool:
    conn, p = ctx.tx, ctx.principal
    plat = str(platform).upper()
    if plat not in ("ANDROID", "IOS", "WEB"):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("platform", "INVALID", "Platform must be ANDROID, IOS, or WEB.")])
    clean_tok = Problems().text(token, "token", required=True, maxlen=1024)
    if clean_tok is None:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("token", "REQUIRED", "Push token is required.")])
    now = datetime.now(timezone.utc)
    existing = (await conn.execute(select(PD).where(PD.c.token == clean_tok, PD.c.platform == plat).with_for_update())).mappings().first()
    if existing is None:
        await conn.execute(insert(PD).values(user_id=p.user_id, platform=plat, token=clean_tok, is_active=True, last_seen_at=now))
    else:
        await conn.execute(update(PD).where(PD.c.id == existing["id"]).values(
            user_id=p.user_id, is_active=True, last_seen_at=now, updated_at=now, version=existing["version"] + 1))
    return True


async def submit_partner_enquiry(ctx: RequestContext, *, input: dict[str, Any]) -> bool:
    conn = ctx.tx
    pr = Problems()
    etype = str(input.get("enquiryType", "")).upper()
    if etype not in ("PARTNER", "CONTACT", "OTHER"):
        pr.add("input.enquiryType", "INVALID", "Enquiry type must be PARTNER, CONTACT, or OTHER.")
    name = pr.text(input.get("name"), "input.name", required=True, maxlen=200)
    message = pr.text(input.get("message"), "input.message", required=True, maxlen=2000)
    business_name = pr.text(input.get("businessName"), "input.businessName", maxlen=200)
    email = pr.text(input.get("email"), "input.email", maxlen=200)
    phone = pr.text(input.get("phone"), "input.phone", maxlen=30)
    pr.raise_if_any()
    ip_hash = sha256_hex(ctx.ip_address) if ctx.ip_address else None
    await conn.execute(insert(PE).values(
        enquiry_type=etype, name=name, business_name=business_name, email=email, phone=phone, message=message, status="NEW", client_ip_hash=ip_hash
    ))
    return True


__all__ = [
    "list_notifications_inbox",
    "mark_notifications_read",
    "list_support_tickets",
    "create_support_ticket",
    "list_announcements",
    "upsert_announcement",
    "list_notification_deliveries",
    "update_notification_preferences",
    "reply_to_ticket",
    "update_support_ticket",
    "register_push_device",
    "submit_partner_enquiry",
]
