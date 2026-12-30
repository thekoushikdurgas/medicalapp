"""Payment collection, verification, and ledger credit posting (FR-FIN-03..05)."""
from __future__ import annotations

import csv
import io
import uuid
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

from sqlalchemy import and_, func, insert, or_, select, update

from app.core.context import RequestContext
from app.core.errors import DomainError, field_error
from app.db import tables as T
from app.graphql.registry import to_gql
from app.services import credit
from app.services.audit import emit_event, write_audit
from app.services.numbering import next_number, today_ist
from app.services.pagination import paginate
from app.services.shops import own_shop, parse_uuid, shop_scope_clause
from app.services.validate import like_pattern, search_term

PM = T.payments
PA = T.payment_allocations
IB = T.invoice_balances
ALLOWED_METHODS = ("CASH", "UPI", "NEFT", "IMPS", "RTGS", "CHEQUE")
ALLOWED_SOURCES = ("RIDER_COLLECTION", "SHOP_SUBMITTED", "ADMIN_ENTRY", "BANK_IMPORT")


async def list_payments(ctx: RequestContext, *, filter: dict[str, Any] | None = None, first: int = 25, after: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    conds = []
    src = PM
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p)
        conds.append(PM.c.shop_id == shop["id"])
    else:
        scope = shop_scope_clause(p)
        if scope is not None:
            src = PM.join(T.shops, T.shops.c.id == PM.c.shop_id)
            conds.append(scope)

    f = filter or {}
    if f.get("statuses"):
        conds.append(PM.c.status.in_(f["statuses"]))
    if f.get("shopId"):
        conds.append(PM.c.shop_id == parse_uuid(f["shopId"], "filter.shopId"))
    if f.get("search"):
        pat = like_pattern(search_term(f["search"], "filter.search"))
        conds.append(or_(PM.c.payment_number.ilike(pat, escape="\\"), PM.c.utr.ilike(pat, escape="\\"), PM.c.cheque_no.ilike(pat, escape="\\")))

    q = select(PM).select_from(src).where(and_(*conds)) if conds else select(PM).select_from(src)
    return await paginate(conn, q, [PM.c.created_at, PM.c.id], to_gql, first=first, after=after, descending=True)


async def record_payment(ctx: RequestContext, *, input: dict[str, Any], idempotency_key: str) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    shop_id = parse_uuid(input.get("shopId"), "input.shopId")
    if p.role == "SHOPKEEPER":
        shop = await own_shop(conn, p)
        if shop["id"] != shop_id:
            raise DomainError("FORBIDDEN")

    existing = (await conn.execute(select(PM).where(and_(PM.c.shop_id == shop_id, PM.c.idempotency_key == idempotency_key)))).mappings().first()
    if existing is not None:
        return to_gql(existing)

    amount = credit.money(input.get("amount"), "input.amount", allow_zero=False)
    method = str(input.get("method", "")).upper()
    if method not in ALLOWED_METHODS:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.method", "INVALID_METHOD", "Unsupported payment method.")])
    source = str(input.get("source", "")).upper()
    if source not in ALLOWED_SOURCES:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("input.source", "INVALID_SOURCE", "Unsupported payment source.")])

    raw_date = input.get("receivedOn")
    received_on = date.fromisoformat(str(raw_date)) if raw_date else today_ist()
    payment_number = await next_number(conn, "PAYMENT", prefix="PAY/")

    row = (await conn.execute(
        insert(PM)
        .values(
            payment_number=payment_number,
            shop_id=shop_id,
            amount=amount,
            currency="INR",
            method=method,
            utr=input.get("utr"),
            cheque_no=input.get("chequeNo"),
            received_on=received_on,
            source=source,
            status="PENDING_CONFIRMATION",
            recorded_by=p.user_id,
            idempotency_key=idempotency_key,
            note=input.get("note"),
        )
        .returning(PM)
    )).mappings().one()

    await write_audit(conn, ctx, action="payment.record", entity_type="payment", entity_id=row["id"], shop_id=shop_id, after={"paymentNumber": payment_number, "amount": str(amount), "method": method})
    return to_gql(row)


async def confirm_payment(ctx: RequestContext, *, payment_id: str, decision: str, reason: str | None = None) -> dict[str, Any]:
    conn, p = ctx.tx, ctx.principal
    pid = parse_uuid(payment_id, "paymentId")
    row = (await conn.execute(select(PM).where(PM.c.id == pid).with_for_update())).mappings().first()
    if row is None:
        raise DomainError("NOT_FOUND")
    if row["status"] != "PENDING_CONFIRMATION":
        raise DomainError("INVALID_STATE", "Payment has already been decided.")

    now = datetime.now(timezone.utc)
    dec = str(decision).upper()
    if dec not in ("APPROVE", "REJECT"):
        raise DomainError("VALIDATION_FAILED", fields=[field_error("decision", "INVALID_DECISION", "Decision must be APPROVE or REJECT.")])

    next_status = "CONFIRMED" if dec == "APPROVE" else "REJECTED"
    updated = (await conn.execute(
        update(PM)
        .where(PM.c.id == pid)
        .values(status=next_status, confirmed_by=p.user_id, confirmed_at=now, note=reason if reason else row["note"], updated_at=now)
        .returning(PM)
    )).mappings().one()

    if next_status == "CONFIRMED":
        ca = (await conn.execute(select(T.credit_accounts).where(T.credit_accounts.c.shop_id == row["shop_id"]).with_for_update())).mappings().first()
        if ca is not None:
            new_balance = (Decimal(str(ca["current_balance"])) - Decimal(str(row["amount"]))).quantize(Decimal("0.01"))
            await conn.execute(update(T.credit_accounts).where(T.credit_accounts.c.id == ca["id"]).values(current_balance=new_balance, updated_at=now))
            await conn.execute(insert(T.ledger_entries).values(
                shop_id=row["shop_id"],
                entry_type="PAYMENT",
                reference_type="PAYMENT",
                reference_id=row["id"],
                debit=Decimal("0.00"),
                credit=Decimal(str(row["amount"])),
                balance_after=new_balance,
                note=f"Payment {row['payment_number']} confirmed",
                created_by=p.user_id,
            ))
        await emit_event(conn, ctx, aggregate_type="payment", aggregate_id=pid, event_type="PaymentConfirmed", data={"shopId": row["shop_id"], "amount": str(row["amount"])})

    await write_audit(conn, ctx, action=f"payment.{next_status.lower()}", entity_type="payment", entity_id=pid, shop_id=row["shop_id"], reason=reason)
    return to_gql(updated)


async def gst_summary_report(ctx: RequestContext, *, date_from: str, date_to: str, warehouse_id: str | None = None) -> dict[str, Any]:
    """Aggregate output GST by HSN code from issued invoices within the date range."""
    from app.services.policy import warehouse_filter

    conn, p = ctx.tx, ctx.principal
    d_from = date.fromisoformat(str(date_from))
    d_to = date.fromisoformat(str(date_to))
    if d_from > d_to:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("dateFrom", "INVALID_RANGE", "dateFrom must be on or before dateTo.")])

    INV, IL = T.invoices, T.invoice_lines
    conds = [INV.c.invoice_date >= d_from, INV.c.invoice_date <= d_to, warehouse_filter(p, INV.c.warehouse_id)]
    if warehouse_id:
        conds.append(INV.c.warehouse_id == parse_uuid(warehouse_id, "warehouseId"))

    q = (
        select(
            IL.c.hsn_code,
            func.count().label("line_count"),
            func.coalesce(func.sum(IL.c.taxable_value), 0).label("taxable_value"),
            func.coalesce(func.sum(IL.c.cgst_amount), 0).label("cgst_amount"),
            func.coalesce(func.sum(IL.c.sgst_amount), 0).label("sgst_amount"),
            func.coalesce(func.sum(IL.c.igst_amount), 0).label("igst_amount"),
        )
        .select_from(IL.join(INV, INV.c.id == IL.c.invoice_id))
        .where(and_(*conds))
        .group_by(IL.c.hsn_code)
        .order_by(IL.c.hsn_code)
        .limit(500)
    )
    rows_raw = list((await conn.execute(q)).mappings().all())
    rows = [
        {
            "hsnCode": r["hsn_code"],
            "lineCount": int(r["line_count"]),
            "taxableValue": f"{Decimal(str(r['taxable_value'])):.2f}",
            "cgstAmount": f"{Decimal(str(r['cgst_amount'])):.2f}",
            "sgstAmount": f"{Decimal(str(r['sgst_amount'])):.2f}",
            "igstAmount": f"{Decimal(str(r['igst_amount'])):.2f}",
            "totalTax": f"{(Decimal(str(r['cgst_amount'])) + Decimal(str(r['sgst_amount'])) + Decimal(str(r['igst_amount']))):.2f}",
        }
        for r in rows_raw
    ]
    return {
        "columns": [
            {"key": "hsnCode", "label": "HSN Code", "type": "string"},
            {"key": "lineCount", "label": "Lines", "type": "number"},
            {"key": "taxableValue", "label": "Taxable Value", "type": "decimal"},
            {"key": "cgstAmount", "label": "CGST", "type": "decimal"},
            {"key": "sgstAmount", "label": "SGST", "type": "decimal"},
            {"key": "igstAmount", "label": "IGST", "type": "decimal"},
            {"key": "totalTax", "label": "Total Tax", "type": "decimal"},
        ],
        "rows": rows,
        "generatedAt": datetime.now(timezone.utc),
        "truncated": len(rows) >= 500,
    }


async def allocate_payment(ctx: RequestContext, *, payment_id: str, allocations: list[dict[str, Any]], idempotency_key: str) -> list[dict[str, Any]]:
    """Allocate a confirmed payment across one or more shop invoices (FR-FIN-03, FR-FIN-07)."""
    conn, p = ctx.tx, ctx.principal
    pid = parse_uuid(payment_id, "paymentId")
    if not allocations:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("allocations", "EMPTY", "Provide at least one allocation.")])

    pm = (await conn.execute(select(PM).where(and_(PM.c.id == pid, shop_scope_clause(p, PM.c.shop_id))).with_for_update())).mappings().first()
    if pm is None:
        raise DomainError("NOT_FOUND")
    if pm["status"] != "CONFIRMED":
        raise DomainError("INVALID_STATE", "Only confirmed payments can be allocated.")

    parsed: list[tuple[uuid.UUID, Decimal, int]] = []
    seen_invoices: set[uuid.UUID] = set()
    total_requested = Decimal("0.00")
    for idx, item in enumerate(allocations):
        inv_id = parse_uuid(item.get("invoiceId"), f"allocations[{idx}].invoiceId")
        if inv_id in seen_invoices:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"allocations[{idx}].invoiceId", "DUPLICATE", "Duplicate invoiceId in allocations.")])
        seen_invoices.add(inv_id)
        amt = credit.money(item.get("amount"), f"allocations[{idx}].amount", allow_zero=False)
        parsed.append((inv_id, amt, idx))
        total_requested += amt

    already_allocated = Decimal(str(
        (await conn.execute(select(func.coalesce(func.sum(PA.c.amount), 0)).where(PA.c.payment_id == pid))).scalar_one()
    ))
    unallocated = (Decimal(str(pm["amount"])) - already_allocated).quantize(Decimal("0.01"))
    if total_requested > unallocated:
        raise DomainError("VALIDATION_FAILED", fields=[field_error("allocations", "EXCEEDS_PAYMENT", "Total allocations exceed unallocated payment amount.")])

    # Lock invoice_balances in deterministic UUID order to prevent deadlocks.
    locked_balances: dict[uuid.UUID, Any] = {}
    for inv_id in sorted(seen_invoices):
        bal = (await conn.execute(select(IB).where(IB.c.invoice_id == inv_id).with_for_update())).mappings().first()
        if bal is None:
            raise DomainError("NOT_FOUND", "Invoice balance not found.")
        if bal["shop_id"] != pm["shop_id"]:
            raise DomainError("VALIDATION_FAILED", fields=[field_error("allocations", "SHOP_MISMATCH", "Invoice belongs to a different shop.")])
        locked_balances[inv_id] = bal

    now = datetime.now(timezone.utc)
    created: list[dict[str, Any]] = []
    for inv_id, amt, idx in parsed:
        bal = locked_balances[inv_id]
        due = (Decimal(str(bal["invoice_total"])) - Decimal(str(bal["amount_paid"])) - Decimal(str(bal["amount_credited"]))).quantize(Decimal("0.01"))
        if amt > due:
            raise DomainError("VALIDATION_FAILED", fields=[field_error(f"allocations[{idx}].amount", "EXCEEDS_INVOICE_DUE", "Allocation exceeds remaining invoice balance.")])

        alloc_row = (await conn.execute(
            insert(PA)
            .values(
                payment_id=pid,
                allocation_type="INVOICE",
                invoice_id=inv_id,
                amount=amt,
                allocated_by=p.user_id,
            )
            .returning(PA)
        )).mappings().one()
        created.append(to_gql(alloc_row))

        new_paid = (Decimal(str(bal["amount_paid"])) + amt).quantize(Decimal("0.01"))
        await conn.execute(update(IB).where(IB.c.invoice_id == inv_id).values(amount_paid=new_paid, updated_at=now))

    await emit_event(conn, ctx, aggregate_type="payment", aggregate_id=pid, event_type="PaymentAllocated", data={"shopId": pm["shop_id"], "totalAllocated": str(total_requested), "count": len(created)})
    await write_audit(conn, ctx, action="payment.allocate", entity_type="payment", entity_id=pid, shop_id=pm["shop_id"], after={"totalAllocated": str(total_requested), "invoiceCount": len(created)})
    return created


async def reconcile_payment_utr(ctx: RequestContext, *, file_id: str, idempotency_key: str) -> dict[str, Any]:
    """Import a bank statement CSV by fileId and match lines against payments by UTR (FR-FIN-04)."""
    conn, p = ctx.tx, ctx.principal
    fid = parse_uuid(file_id, "fileId")
    file_row = (await conn.execute(select(T.files).where(T.files.c.id == fid).with_for_update())).mappings().first()
    if file_row is None:
        raise DomainError("NOT_FOUND")

    raw_bytes: bytes | None = None
    if getattr(ctx, "storage", None) is not None:
        raw_bytes = await ctx.storage.get(file_row["storage_key"])

    parsed_lines: list[tuple[str, Decimal, date | None]] = []
    if raw_bytes:
        text = raw_bytes.decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(text))
        for idx, row in enumerate(reader):
            norm = {str(k).strip().lower(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() if k is not None}
            utr = norm.get("utr") or ""
            if not utr:
                continue
            amt = credit.money(norm.get("amount"), f"row[{idx}].amount", allow_zero=False)
            raw_bd = norm.get("bank_date") or norm.get("bankdate") or norm.get("date")
            bd = date.fromisoformat(raw_bd) if raw_bd else None
            parsed_lines.append((utr, amt, bd))

    batch_no = await next_number(conn, "UTR_BATCH", prefix="UTR/")
    batch = (await conn.execute(
        insert(T.utr_reconciliation_batches)
        .values(
            batch_no=batch_no,
            file_id=fid,
            status="RUNNING",
            total_rows=len(parsed_lines),
            matched_rows=0,
            unmatched_rows=0,
            created_by=p.user_id,
        )
        .returning(T.utr_reconciliation_batches)
    )).mappings().one()

    now = datetime.now(timezone.utc)
    today = today_ist()
    matched = 0
    unmatched = 0
    for utr, amt, bd in parsed_lines:
        matches = list((await conn.execute(select(PM).where(PM.c.utr == utr).with_for_update())).mappings().all())
        match_status = "UNMATCHED"
        payment_id = None
        note = None
        if len(matches) == 0:
            unmatched += 1
        elif len(matches) > 1:
            match_status = "AMBIGUOUS"
            unmatched += 1
        else:
            pm = matches[0]
            payment_id = pm["id"]
            dup = (await conn.execute(
                select(T.utr_reconciliation_lines.c.id).where(
                    and_(T.utr_reconciliation_lines.c.payment_id == pm["id"], T.utr_reconciliation_lines.c.match_status == "MATCHED")
                )
            )).first()
            if dup is not None:
                match_status = "DUPLICATE"
                unmatched += 1
            elif Decimal(str(pm["amount"])) != amt:
                match_status = "UNMATCHED"
                note = "Amount mismatch"
                unmatched += 1
            else:
                match_status = "MATCHED"
                matched += 1
                if pm["status"] == "PENDING_CONFIRMATION":
                    await conn.execute(
                        update(PM).where(PM.c.id == pm["id"]).values(status="CONFIRMED", confirmed_by=p.user_id, confirmed_at=now, updated_at=now)
                    )
                    ca = (await conn.execute(select(T.credit_accounts).where(T.credit_accounts.c.shop_id == pm["shop_id"]).with_for_update())).mappings().first()
                    if ca is not None:
                        new_bal = (Decimal(str(ca["outstanding_balance"])) - Decimal(str(pm["amount"]))).quantize(Decimal("0.01"))
                        await conn.execute(update(T.credit_accounts).where(T.credit_accounts.c.shop_id == pm["shop_id"]).values(outstanding_balance=new_bal, updated_at=now))
                        await conn.execute(insert(T.ledger_entries).values(
                            shop_id=pm["shop_id"],
                            entry_type="PAYMENT",
                            entry_date=today,
                            debit=Decimal("0.00"),
                            credit=Decimal(str(pm["amount"])),
                            balance_after=new_bal,
                            reference_type="PAYMENT",
                            reference_id=pm["id"],
                            narration=f"Payment {pm['payment_number']} reconciled via UTR {utr}",
                            created_by=p.user_id,
                        ))
                    await emit_event(conn, ctx, aggregate_type="payment", aggregate_id=pm["id"], event_type="PaymentConfirmed", data={"shopId": pm["shop_id"], "amount": str(pm["amount"])})

        await conn.execute(
            insert(T.utr_reconciliation_lines).values(
                batch_id=batch["id"],
                utr=utr,
                amount=amt,
                bank_date=bd,
                match_status=match_status,
                payment_id=payment_id,
                note=note,
            )
        )

    final_batch = (await conn.execute(
        update(T.utr_reconciliation_batches)
        .where(T.utr_reconciliation_batches.c.id == batch["id"])
        .values(status="COMPLETED", matched_rows=matched, unmatched_rows=unmatched, updated_at=now)
        .returning(T.utr_reconciliation_batches)
    )).mappings().one()

    await emit_event(conn, ctx, aggregate_type="utr_reconciliation_batch", aggregate_id=batch["id"], event_type="UtrReconciled", data={"batchNo": batch_no, "totalRows": len(parsed_lines), "matchedRows": matched, "unmatchedRows": unmatched})
    await write_audit(conn, ctx, action="payment.reconcile_utr", entity_type="utr_reconciliation_batch", entity_id=batch["id"], after={"batchNo": batch_no, "matchedRows": matched, "unmatchedRows": unmatched})
    return to_gql(final_batch)


async def payment_collection_reports(ctx: RequestContext, *, as_of: str | None = None, shop_id: str | None = None, warehouse_id: str | None = None) -> dict[str, Any]:
    """Aggregate payment collections by method and status as of a date (FR-FIN-06)."""
    conn, p = ctx.tx, ctx.principal
    as_of_date = date.fromisoformat(str(as_of)) if as_of else today_ist()
    conds = [PM.c.received_on <= as_of_date]
    if shop_id:
        conds.append(PM.c.shop_id == parse_uuid(shop_id, "shopId"))

    scope = shop_scope_clause(p)
    src = PM
    if scope is not None or warehouse_id:
        src = PM.join(T.shops, T.shops.c.id == PM.c.shop_id)
        if scope is not None:
            conds.append(scope)
        if warehouse_id:
            wid = parse_uuid(warehouse_id, "warehouseId")
            conds.append(T.shops.c.home_warehouse_id == wid)

    q = (
        select(
            PM.c.method,
            PM.c.status,
            func.count().label("payment_count"),
            func.coalesce(func.sum(PM.c.amount), 0).label("total_amount"),
        )
        .select_from(src)
        .where(and_(*conds))
        .group_by(PM.c.method, PM.c.status)
        .order_by(PM.c.method, PM.c.status)
        .limit(500)
    )
    rows_raw = list((await conn.execute(q)).mappings().all())
    rows = [
        {
            "method": r["method"],
            "status": r["status"],
            "paymentCount": int(r["payment_count"]),
            "totalAmount": f"{Decimal(str(r['total_amount'])):.2f}",
        }
        for r in rows_raw
    ]
    return {
        "columns": [
            {"key": "method", "label": "Method", "type": "string"},
            {"key": "status", "label": "Status", "type": "string"},
            {"key": "paymentCount", "label": "Payments", "type": "number"},
            {"key": "totalAmount", "label": "Total Amount", "type": "decimal"},
        ],
        "rows": rows,
        "generatedAt": datetime.now(timezone.utc),
        "truncated": len(rows) >= 500,
    }


__all__ = [
    "list_payments",
    "record_payment",
    "confirm_payment",
    "allocate_payment",
    "reconcile_payment_utr",
    "payment_collection_reports",
    "gst_summary_report",
]
