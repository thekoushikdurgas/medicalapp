from collections.abc import AsyncGenerator
from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID

import strawberry
from graphql import GraphQLError
from sqlalchemy import exists, or_, select
from strawberry.extensions import MaxTokensLimiter, QueryDepthLimiter
from strawberry.fastapi import GraphQLRouter
from strawberry.scalars import JSON

from app.core.config import settings
from app.core.permissions import PermissionDeniedError, Role
from app.db.models import (
    DeliveryStatus,
    GoodsReceipt,
    PodEvidenceType,
    Product,
    PurchaseOrder,
    StockBatch,
    SupplierUser,
)
from app.events.bus import get_event_bus
from app.graphql.context import get_context
from app.services.auth_service import (
    AuthError,
    create_managed_user,
    login_user,
    refresh_user_tokens,
    register_shopkeeper_account,
    revoke_session,
)
from app.services.auth_service import (
    request_password_reset as svc_request_password_reset,
)
from app.services.auth_service import (
    reset_password as svc_reset_password,
)
from app.services.auth_service import (
    update_user_role as svc_update_user_role,
)
from app.services.catalog_service import (
    CatalogError,
)
from app.services.catalog_service import (
    create_product as svc_create_product,
)
from app.services.chemist_service import (
    ChemistError,
)
from app.services.chemist_service import (
    review_chemist as svc_review_chemist,
)
from app.services.chemist_service import (
    update_credit_limit as svc_update_credit_limit,
)
from app.services.delivery_service import (
    DeliveryError,
)
from app.services.delivery_service import (
    assign_delivery as svc_assign_delivery,
)
from app.services.delivery_service import (
    confirm_delivery_pickup as svc_confirm_pickup,
)
from app.services.delivery_service import (
    list_my_deliveries as svc_list_my_deliveries,
)
from app.services.delivery_service import (
    mark_delivery_failed as svc_mark_delivery_failed,
)
from app.services.delivery_service import (
    submit_proof_of_delivery as svc_submit_pod,
)
from app.services.delivery_service import (
    update_delivery_status as svc_update_delivery_status,
)
from app.services.inventory_service import (
    InventoryError,
)
from app.services.inventory_service import (
    adjust_stock as svc_adjust_stock,
)
from app.services.inventory_service import (
    get_expiry_alerts as svc_expiry_alerts,
)
from app.services.inventory_service import (
    get_low_stock_alerts as svc_low_stock_alerts,
)
from app.services.inventory_service import (
    quarantine_batch as svc_quarantine_batch,
)
from app.services.inventory_service import (
    recall_batch as svc_recall_batch,
)
from app.services.inventory_service import (
    record_damage as svc_record_damage,
)
from app.services.inventory_service import (
    transfer_stock as svc_transfer_stock,
)
from app.services.invoice_service import (
    InvoiceError,
)
from app.services.invoice_service import (
    generate_invoice_from_order as svc_generate_invoice,
)
from app.services.invoice_service import (
    list_invoices as svc_list_invoices,
)
from app.services.ledger_service import (
    LedgerError,
)
from app.services.ledger_service import (
    record_payment as svc_record_payment,
)
from app.services.notification_service import (
    NotificationError,
)
from app.services.notification_service import (
    list_my_notifications as svc_list_notifications,
)
from app.services.notification_service import (
    mark_notification_read as svc_mark_notification_read,
)
from app.services.order_service import (
    CreditLimitExceededError,
    OrderError,
    ShopkeeperNotApprovedError,
)
from app.services.order_service import (
    OrderLineInput as SvcOrderLineInput,
)
from app.services.order_service import (
    list_orders as svc_list_orders,
)
from app.services.order_service import (
    place_order as svc_place_order,
)
from app.services.pricing_service import (
    PricingError,
    StaffPricingView,
)
from app.services.pricing_service import (
    resolve_product_pricing as svc_resolve_pricing,
)
from app.services.procurement_service import (
    ProcurementError,
)
from app.services.procurement_service import (
    approve_purchase_order as svc_approve_po,
)
from app.services.procurement_service import (
    close_purchase_order as svc_close_po,
)
from app.services.procurement_service import (
    create_purchase_order as svc_create_po,
)
from app.services.procurement_service import (
    receive_goods as svc_receive_goods,
)
from app.services.procurement_service import (
    send_purchase_order_to_supplier as svc_send_po,
)
from app.services.procurement_service import (
    submit_purchase_invoice as svc_submit_invoice,
)
from app.services.procurement_service import (
    submit_purchase_order as svc_submit_po,
)
from app.services.procurement_service import (
    supplier_acknowledge_purchase_order as svc_ack_po,
)
from app.services.reporting_service import (
    ReportingError,
)
from app.services.reporting_service import (
    export_report_csv as svc_export_report_csv,
)
from app.services.reporting_service import (
    get_chemist_statement_report as svc_chemist_statement_report,
)
from app.services.reporting_service import (
    get_inventory_health_report as svc_inventory_health_report,
)
from app.services.reporting_service import (
    get_sales_summary_report as svc_sales_summary_report,
)
from app.services.reporting_service import (
    get_supplier_settlement_report as svc_supplier_settlement_report,
)
from app.services.returns_service import (
    ReturnsError,
)
from app.services.returns_service import (
    create_invoice_return as svc_create_invoice_return,
)
from app.services.supplier_service import (
    SupplierError,
)
from app.services.supplier_service import (
    list_supplier_offers as svc_list_offers,
)
from app.services.supplier_service import (
    onboard_supplier as svc_onboard_supplier,
)
from app.services.supplier_service import (
    review_supplier as svc_review_supplier,
)
from app.services.supplier_service import (
    submit_supplier_offer as svc_submit_offer,
)
from app.services.warehouse_service import (
    WarehouseError,
)
from app.services.warehouse_service import (
    confirm_order_and_allocate as svc_confirm_order,
)
from app.services.warehouse_service import (
    generate_delivery_challan as svc_generate_challan,
)
from app.services.warehouse_service import (
    get_warehouse_queue as svc_warehouse_queue,
)
from app.services.warehouse_service import (
    pack_order as svc_pack_order,
)
from app.services.warehouse_service import (
    verify_picking as svc_verify_picking,
)


@strawberry.type
class UserType:
    id: strawberry.ID
    full_name: str
    role: str
    email: str | None
    phone: str | None
    is_active: bool


@strawberry.type
class ProductType:
    id: strawberry.ID
    name: str
    composition: str | None
    manufacturer: str | None
    pack_size: str
    hsn_code: str | None
    category: str | None
    mrp: Decimal | None
    availability: str


@strawberry.type
class AuthPayload:
    access_token: str
    refresh_token: str
    token_type: str
    user: UserType


@strawberry.type
class MessagePayload:
    message: str


@strawberry.type
class AuthErrorType:
    code: str
    message: str


@strawberry.type
class SupplierType:
    id: strawberry.ID
    code: str
    business_name: str
    verification_status: str
    is_active: bool


@strawberry.type
class SupplierOfferType:
    id: strawberry.ID
    supplier_id: strawberry.ID
    product_id: strawberry.ID
    pack_size: str
    quoted_rate: Decimal
    min_order_qty: int
    review_status: str


@strawberry.type
class PurchaseOrderType:
    id: strawberry.ID
    po_number: str
    supplier_id: strawberry.ID
    warehouse_id: strawberry.ID
    status: str
    total_amount: Decimal


@strawberry.type
class GoodsReceiptType:
    id: strawberry.ID
    grn_number: str
    supplier_id: strawberry.ID
    warehouse_id: strawberry.ID
    status: str


@strawberry.type
class StockBatchType:
    id: strawberry.ID
    product_id: strawberry.ID
    warehouse_id: strawberry.ID | None
    batch_number: str
    expiry_date: date
    quantity_available: int
    quantity_reserved: int
    quality_status: str


@strawberry.type
class ProductPricingType:
    product_id: strawberry.ID
    quantity: int
    free_quantity: int
    mrp: Decimal | None
    unit_trade_rate: Decimal
    taxable_amount: Decimal
    total_tax: Decimal
    grand_total: Decimal
    supplier_purchase_cost: Decimal | None = None
    margin_amount: Decimal | None = None


@strawberry.type
class OrderType:
    id: strawberry.ID
    order_number: str
    shopkeeper_id: strawberry.ID
    status: str
    net_amount: Decimal


@strawberry.type
class DeliveryChallanType:
    id: strawberry.ID
    challan_number: str
    order_id: strawberry.ID
    total_cartons: int
    status: str


@strawberry.type
class InvoiceReturnType:
    id: strawberry.ID
    return_number: str
    credit_note_number: str | None
    restock_status: str
    grand_refund: Decimal


@strawberry.type
class InvoiceType:
    id: strawberry.ID
    invoice_number: str
    order_id: strawberry.ID | None
    shopkeeper_id: strawberry.ID
    grand_total: Decimal
    status: str


@strawberry.type
class DeliveryAssignmentType:
    id: strawberry.ID
    order_id: strawberry.ID
    delivery_boy_id: strawberry.ID
    status: str


@strawberry.type
class NotificationType:
    id: strawberry.ID
    title: str
    message: str
    event_type: str
    is_read: bool


@strawberry.type
class DomainEventType:
    event_type: str
    entity_id: str
    message: str


@strawberry.input
class ReturnItemInput:
    invoice_line_id: strawberry.ID
    quantity: int


@strawberry.input
class PickedItemInput:
    order_item_id: strawberry.ID
    picked_quantity: int
    short_pick_reason: str | None = None


@strawberry.input
class OrderLineGqlInput:
    product_id: strawberry.ID
    quantity: int


@strawberry.input
class PurchaseOrderItemInput:
    product_id: strawberry.ID
    ordered_qty: int
    unit_cost: Decimal
    free_qty: int = 0
    discount_pct: Decimal = Decimal("0.00")
    tax_rate_pct: Decimal = Decimal("0.00")


@strawberry.input
class GoodsReceiptLineInput:
    product_id: strawberry.ID
    batch_number: str
    expiry_date: date
    received_qty: int
    accepted_qty: int
    rejected_qty: int = 0
    free_qty: int = 0
    purchase_rate: Decimal = Decimal("0.00")
    mrp: Decimal = Decimal("0.00")


AuthResult = Annotated[AuthPayload | AuthErrorType, strawberry.union("AuthResult")]
UserResult = Annotated[UserType | AuthErrorType, strawberry.union("UserResult")]
MessageResult = Annotated[MessagePayload | AuthErrorType, strawberry.union("MessageResult")]
SupplierResult = Annotated[SupplierType | AuthErrorType, strawberry.union("SupplierResult")]
SupplierOfferResult = Annotated[SupplierOfferType | AuthErrorType, strawberry.union("SupplierOfferResult")]
PurchaseOrderResult = Annotated[PurchaseOrderType | AuthErrorType, strawberry.union("PurchaseOrderResult")]
GoodsReceiptResult = Annotated[GoodsReceiptType | AuthErrorType, strawberry.union("GoodsReceiptResult")]
StockBatchResult = Annotated[StockBatchType | AuthErrorType, strawberry.union("StockBatchResult")]
ProductResult = Annotated[ProductType | AuthErrorType, strawberry.union("ProductResult")]
OrderResult = Annotated[OrderType | AuthErrorType, strawberry.union("OrderResult")]
DeliveryChallanResult = Annotated[DeliveryChallanType | AuthErrorType, strawberry.union("DeliveryChallanResult")]
InvoiceReturnResult = Annotated[InvoiceReturnType | AuthErrorType, strawberry.union("InvoiceReturnResult")]
InvoiceResult = Annotated[InvoiceType | AuthErrorType, strawberry.union("InvoiceResult")]
DeliveryResult = Annotated[DeliveryAssignmentType | AuthErrorType, strawberry.union("DeliveryResult")]


def _to_user_type(user) -> UserType:
    role_val = user.role.value if hasattr(user.role, "value") else str(user.role)
    return UserType(
        id=strawberry.ID(str(user.id)),
        full_name=user.full_name,
        role=role_val,
        email=user.email,
        phone=user.phone,
        is_active=user.is_active,
    )


def _client_ip(info: strawberry.Info) -> str | None:
    req = info.context.get("request")
    if req is None or req.client is None:
        return None
    return req.client.host


def _parse_uuid(value: strawberry.ID | str, field_name: str) -> UUID:
    try:
        return UUID(str(value))
    except ValueError as exc:
        raise ValueError(f"Invalid {field_name}") from exc


async def _resolve_supplier_ids(db, actor) -> set[UUID] | None:
    role_val = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
    if role_val != Role.SUPPLIER.value:
        return None
    rows = (
        await db.execute(
            select(SupplierUser.supplier_id).where(SupplierUser.user_id == actor.id, SupplierUser.is_active.is_(True))
        )
    ).scalars().all()
    return set(rows)


@strawberry.type
class Query:
    @strawberry.field
    def health(self, info: strawberry.Info) -> str:
        return "ok"

    @strawberry.field
    def me(self, info: strawberry.Info) -> UserResult:
        user = info.context.get("user")
        if not user:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        return _to_user_type(user)

    @strawberry.field
    async def products(
        self,
        info: strawberry.Info,
        search: str | None = None,
        category: str | None = None,
        page: int = 1,
        per_page: int = 20,
    ) -> list[ProductType]:
        user = info.context.get("user")
        role_val = user.role.value if user and hasattr(user.role, "value") else (str(user.role) if user else None)
        if not user or role_val not in {r.value for r in Role}:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        if page < 1 or per_page < 1 or per_page > 100:
            raise GraphQLError("Invalid pagination", extensions={"code": "BAD_USER_INPUT"})

        in_stock = exists(
            select(StockBatch.id).where(
                StockBatch.product_id == Product.id,
                StockBatch.quantity_available > 0,
                StockBatch.expiry_date > date.today(),
                StockBatch.is_quarantined.is_(False),
            )
        )
        stmt = select(Product, in_stock.label("in_stock")).where(Product.is_active.is_(True))
        if search:
            term = f"%{search.strip()}%"
            stmt = stmt.where(
                or_(
                    Product.name.ilike(term),
                    Product.composition.ilike(term),
                    Product.manufacturer.ilike(term),
                )
            )
        if category:
            stmt = stmt.where(Product.category == category)
        stmt = (
            stmt.order_by(Product.display_priority.asc(), Product.name.asc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        )
        rows = (await info.context["db"].execute(stmt)).all()
        output = []
        for p, available in rows:
            # Retail-facing stock is deliberately a coarse availability flag.
            output.append(
                ProductType(
                    id=strawberry.ID(str(p.id)),
                    name=p.name,
                    composition=p.composition,
                    manufacturer=p.manufacturer,
                    pack_size=p.pack_size,
                    hsn_code=p.hsn_code,
                    category=p.category,
                    mrp=p.default_mrp,
                    availability="IN_STOCK" if available else "OUT_OF_STOCK",
                )
            )
        return output

    @strawberry.field
    async def supplier_offers(self, info: strawberry.Info, supplier_id: strawberry.ID) -> list[SupplierOfferType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            sup_uuid = _parse_uuid(supplier_id, "supplier_id")
            supplier_ids = await _resolve_supplier_ids(info.context["db"], actor)
            offers = await svc_list_offers(
                info.context["db"],
                actor=actor,
                supplier_id=sup_uuid,
                user_supplier_ids=supplier_ids,
            )
        except ValueError as exc:
            raise GraphQLError(str(exc), extensions={"code": "BAD_USER_INPUT"})
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        return [
            SupplierOfferType(
                id=strawberry.ID(str(o.id)),
                supplier_id=strawberry.ID(str(o.supplier_id)),
                product_id=strawberry.ID(str(o.product_id)),
                pack_size=o.pack_size,
                quoted_rate=o.quoted_rate,
                min_order_qty=o.min_order_qty,
                review_status=o.review_status.value,
            )
            for o in offers
        ]

    @strawberry.field
    async def purchase_orders(self, info: strawberry.Info, supplier_id: strawberry.ID | None = None) -> list[PurchaseOrderType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        stmt = select(PurchaseOrder).order_by(PurchaseOrder.created_at.desc())
        role_val = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
        if role_val in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}:
            if supplier_id is not None:
                try:
                    stmt = stmt.where(PurchaseOrder.supplier_id == _parse_uuid(supplier_id, "supplier_id"))
                except ValueError as exc:
                    raise GraphQLError(str(exc), extensions={"code": "BAD_USER_INPUT"})
        else:
            supplier_ids = await _resolve_supplier_ids(info.context["db"], actor)
            if not supplier_ids:
                raise GraphQLError("Insufficient permissions", extensions={"code": "FORBIDDEN"})
            stmt = stmt.where(PurchaseOrder.supplier_id.in_(supplier_ids))
        pos = (await info.context["db"].execute(stmt)).scalars().all()
        return [
            PurchaseOrderType(
                id=strawberry.ID(str(po.id)),
                po_number=po.po_number,
                supplier_id=strawberry.ID(str(po.supplier_id)),
                warehouse_id=strawberry.ID(str(po.warehouse_id)),
                status=po.status.value,
                total_amount=po.total_amount,
            )
            for po in pos
        ]

    @strawberry.field
    async def goods_receipts(self, info: strawberry.Info) -> list[GoodsReceiptType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        role_val = actor.role.value if hasattr(actor.role, "value") else str(actor.role)
        if role_val not in {Role.SUPER_ADMIN.value, Role.ADMIN.value, Role.WAREHOUSE.value}:
            raise GraphQLError("Insufficient permissions", extensions={"code": "FORBIDDEN"})
        grns = (await info.context["db"].execute(select(GoodsReceipt).order_by(GoodsReceipt.created_at.desc()))).scalars().all()
        return [
            GoodsReceiptType(
                id=strawberry.ID(str(g.id)),
                grn_number=g.grn_number,
                supplier_id=strawberry.ID(str(g.supplier_id)),
                warehouse_id=strawberry.ID(str(g.warehouse_id)),
                status=g.status.value,
            )
            for g in grns
        ]

    @strawberry.field
    async def expiry_alerts(self, info: strawberry.Info, days_ahead: int = 90) -> list[StockBatchType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            batches = await svc_expiry_alerts(info.context["db"], actor=actor, days_ahead=days_ahead)
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        except InventoryError as exc:
            raise GraphQLError(exc.message, extensions={"code": "BAD_USER_INPUT"})
        return [_to_batch_type(b) for b in batches]

    @strawberry.field
    async def product_pricing(
        self, info: strawberry.Info, product_id: strawberry.ID, quantity: int = 1
    ) -> ProductPricingType:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            view = await svc_resolve_pricing(
                info.context["db"],
                actor=actor,
                product_id=_parse_uuid(product_id, "product_id"),
                quantity=quantity,
            )
        except ValueError as exc:
            raise GraphQLError(str(exc), extensions={"code": "BAD_USER_INPUT"})
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        except PricingError as exc:
            raise GraphQLError(exc.message, extensions={"code": "BAD_USER_INPUT"})
        is_staff_view = isinstance(view, StaffPricingView)
        return ProductPricingType(
            product_id=strawberry.ID(str(view.product_id)),
            quantity=view.quantity,
            free_quantity=view.free_qty,
            mrp=view.mrp,
            unit_trade_rate=view.chemist_visible_price,
            taxable_amount=view.taxable_value,
            total_tax=view.total_tax,
            grand_total=view.line_total,
            supplier_purchase_cost=view.supplier_purchase_cost if is_staff_view else None,
            margin_amount=view.margin_amount if is_staff_view else None,
        )

    @strawberry.field
    async def warehouse_queue(self, info: strawberry.Info) -> list[OrderType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            orders = await svc_warehouse_queue(info.context["db"], actor=actor)
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        return [
            OrderType(
                id=strawberry.ID(str(o.id)),
                order_number=o.order_number,
                shopkeeper_id=strawberry.ID(str(o.shopkeeper_id)),
                status=o.status.value,
                net_amount=o.net_amount,
            )
            for o in orders
        ]

    @strawberry.field
    async def orders(self, info: strawberry.Info) -> list[OrderType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            items = await svc_list_orders(info.context["db"], actor=actor)
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        return [
            OrderType(
                id=strawberry.ID(str(o.id)),
                order_number=o.order_number,
                shopkeeper_id=strawberry.ID(str(o.shopkeeper_id)),
                status=o.status.value,
                net_amount=o.net_amount,
            )
            for o in items
        ]

    @strawberry.field
    async def invoices(self, info: strawberry.Info) -> list[InvoiceType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            invs = await svc_list_invoices(
                info.context["db"],
                actor_role=actor.role.value if hasattr(actor.role, "value") else str(actor.role),
                actor_user_id=actor.id,
            )
        except InvoiceError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        return [
            InvoiceType(
                id=strawberry.ID(str(i.id)),
                invoice_number=i.invoice_number,
                order_id=strawberry.ID(str(i.order_id)) if i.order_id else None,
                shopkeeper_id=strawberry.ID(str(i.shopkeeper_id)),
                grand_total=i.grand_total,
                status=i.status.value,
            )
            for i in invs
        ]

    @strawberry.field
    async def my_deliveries(self, info: strawberry.Info) -> list[DeliveryAssignmentType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            items = await svc_list_my_deliveries(info.context["db"], actor=actor)
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        return [
            DeliveryAssignmentType(
                id=strawberry.ID(str(d.id)),
                order_id=strawberry.ID(str(d.order_id)),
                delivery_boy_id=strawberry.ID(str(d.delivery_boy_id)),
                status=d.status.value,
            )
            for d in items
        ]

    @strawberry.field
    async def my_notifications(self, info: strawberry.Info) -> list[NotificationType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        notifs = await svc_list_notifications(info.context["db"], user_id=actor.id)
        return [
            NotificationType(
                id=strawberry.ID(str(n.id)),
                title=n.title,
                message=getattr(n, "body", None) or getattr(n, "message", ""),
                event_type=getattr(n, "notification_type", None) or getattr(n, "event_type", ""),
                is_read=n.is_read,
            )
            for n in notifs
        ]

    @strawberry.field
    async def sales_summary_report(self, info: strawberry.Info) -> JSON:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            return await svc_sales_summary_report(info.context["db"], actor=actor)
        except (PermissionDeniedError, ReportingError) as exc:
            raise GraphQLError(str(exc), extensions={"code": "FORBIDDEN"})

    @strawberry.field
    async def inventory_health_report(self, info: strawberry.Info) -> JSON:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            return await svc_inventory_health_report(info.context["db"], actor=actor)
        except (PermissionDeniedError, ReportingError) as exc:
            raise GraphQLError(str(exc), extensions={"code": "FORBIDDEN"})

    @strawberry.field
    async def chemist_statement_report(
        self, info: strawberry.Info, shopkeeper_profile_id: strawberry.ID
    ) -> JSON:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            return await svc_chemist_statement_report(
                info.context["db"],
                actor=actor,
                shopkeeper_profile_id=_parse_uuid(shopkeeper_profile_id, "shopkeeper_profile_id"),
            )
        except ValueError as exc:
            raise GraphQLError(str(exc), extensions={"code": "BAD_USER_INPUT"})
        except (PermissionDeniedError, ReportingError) as exc:
            raise GraphQLError(str(exc), extensions={"code": "FORBIDDEN"})

    @strawberry.field
    async def supplier_settlement_report(self, info: strawberry.Info, supplier_id: strawberry.ID) -> JSON:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            supplier_ids = await _resolve_supplier_ids(info.context["db"], actor)
            return await svc_supplier_settlement_report(
                info.context["db"],
                actor=actor,
                supplier_id=_parse_uuid(supplier_id, "supplier_id"),
                user_supplier_ids=supplier_ids,
            )
        except ValueError as exc:
            raise GraphQLError(str(exc), extensions={"code": "BAD_USER_INPUT"})
        except (PermissionDeniedError, ReportingError) as exc:
            raise GraphQLError(str(exc), extensions={"code": "FORBIDDEN"})

    @strawberry.field
    async def export_report_csv(self, info: strawberry.Info, report_type: str) -> str:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            if report_type == "sales":
                data = await svc_sales_summary_report(info.context["db"], actor=actor)
                rows = [data]
            elif report_type == "inventory":
                data = await svc_inventory_health_report(info.context["db"], actor=actor)
                rows = [data]
            else:
                raise GraphQLError("Unsupported report_type", extensions={"code": "BAD_USER_INPUT"})
            return svc_export_report_csv(rows)
        except (PermissionDeniedError, ReportingError) as exc:
            raise GraphQLError(str(exc), extensions={"code": "FORBIDDEN"})

    @strawberry.field
    async def low_stock_alerts(self, info: strawberry.Info, threshold: int = 20) -> list[StockBatchType]:
        actor = info.context.get("user")
        if not actor:
            raise GraphQLError("Authentication required", extensions={"code": "UNAUTHENTICATED"})
        try:
            batches = await svc_low_stock_alerts(info.context["db"], actor=actor, threshold=threshold)
        except PermissionDeniedError as exc:
            raise GraphQLError(exc.message, extensions={"code": "FORBIDDEN"})
        except InventoryError as exc:
            raise GraphQLError(exc.message, extensions={"code": "BAD_USER_INPUT"})
        return [_to_batch_type(b) for b in batches]


@strawberry.type
class Mutation:
    @strawberry.mutation
    async def login(self, info: strawberry.Info, identifier: str, password: str) -> AuthResult:
        req = info.context.get("request")
        user_agent = req.headers.get("user-agent") if req else None
        try:
            access, refresh, user = await login_user(
                info.context["db"],
                identifier=identifier,
                password=password,
                ip_address=_client_ip(info),
                user_agent=user_agent,
            )
            return AuthPayload(
                access_token=access,
                refresh_token=refresh,
                token_type="Bearer",
                user=_to_user_type(user),
            )
        except AuthError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def refresh_token(self, info: strawberry.Info, refresh_token: str) -> AuthResult:
        try:
            access, refresh, user = await refresh_user_tokens(
                info.context["db"],
                refresh_token=refresh_token,
                ip_address=_client_ip(info),
            )
            return AuthPayload(
                access_token=access,
                refresh_token=refresh,
                token_type="Bearer",
                user=_to_user_type(user),
            )
        except AuthError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def logout(self, info: strawberry.Info) -> MessageResult:
        user = info.context.get("user")
        if not user:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        await revoke_session(
            info.context["db"],
            user_id=user.id,
            session_id=info.context.get("session_id"),
            ip_address=_client_ip(info),
        )
        return MessagePayload(message="Logged out successfully")

    @strawberry.mutation
    async def request_password_reset(self, info: strawberry.Info, identifier: str) -> MessageResult:
        await svc_request_password_reset(
            info.context["db"],
            identifier=identifier,
            ip_address=_client_ip(info),
        )
        return MessagePayload(message="If an active account exists, a password reset instruction has been issued.")

    @strawberry.mutation
    async def reset_password(self, info: strawberry.Info, token: str, new_password: str) -> MessageResult:
        try:
            await svc_reset_password(
                info.context["db"],
                token=token,
                new_password=new_password,
                ip_address=_client_ip(info),
            )
            return MessagePayload(message="Password updated successfully")
        except AuthError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def register_shopkeeper(
        self,
        info: strawberry.Info,
        full_name: str,
        phone: str,
        password: str,
        shop_name: str,
        shop_address: str,
        email: str | None = None,
        gstin: str | None = None,
        drug_license_no: str | None = None,
        area: str | None = None,
    ) -> MessageResult:
        try:
            await register_shopkeeper_account(
                info.context["db"],
                full_name=full_name,
                phone=phone,
                password=password,
                shop_name=shop_name,
                shop_address=shop_address,
                email=email,
                gstin=gstin,
                drug_license_no=drug_license_no,
                area=area,
                ip_address=_client_ip(info),
            )
            return MessagePayload(message="Registration received. Your account is pending operations verification.")
        except AuthError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def create_user(
        self,
        info: strawberry.Info,
        full_name: str,
        phone: str,
        password: str,
        role: str,
        email: str | None = None,
    ) -> UserResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            user = await create_managed_user(
                info.context["db"],
                actor=actor,
                full_name=full_name,
                phone=phone,
                password=password,
                role=role,
                email=email,
                ip_address=_client_ip(info),
            )
            return _to_user_type(user)
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except AuthError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def update_user_role(
        self,
        info: strawberry.Info,
        user_id: strawberry.ID,
        role: str,
    ) -> UserResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            target_uuid = UUID(str(user_id))
        except ValueError:
            return AuthErrorType(code="VALIDATION_ERROR", message="Invalid user_id")
        try:
            user = await svc_update_user_role(
                info.context["db"],
                actor=actor,
                target_user_id=target_uuid,
                new_role=role,
                ip_address=_client_ip(info),
            )
            return _to_user_type(user)
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except AuthError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def onboard_supplier(
        self,
        info: strawberry.Info,
        code: str,
        business_name: str,
        gstin: str | None = None,
        drug_license_no: str | None = None,
        email: str | None = None,
        phone: str | None = None,
    ) -> SupplierResult:
        try:
            s = await svc_onboard_supplier(
                info.context["db"],
                code=code,
                business_name=business_name,
                gstin=gstin,
                drug_license_no=drug_license_no,
                email=email,
                phone=phone,
                actor=info.context.get("user"),
                ip_address=_client_ip(info),
            )
            return SupplierType(
                id=strawberry.ID(str(s.id)),
                code=s.code,
                business_name=s.business_name,
                verification_status=s.verification_status.value,
                is_active=s.is_active,
            )
        except SupplierError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def review_supplier(
        self,
        info: strawberry.Info,
        supplier_id: strawberry.ID,
        approve: bool,
        rejection_reason: str | None = None,
    ) -> SupplierResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            sup_uuid = _parse_uuid(supplier_id, "supplier_id")
            s = await svc_review_supplier(
                info.context["db"],
                actor=actor,
                supplier_id=sup_uuid,
                approve=approve,
                rejection_reason=rejection_reason,
                ip_address=_client_ip(info),
            )
            return SupplierType(
                id=strawberry.ID(str(s.id)),
                code=s.code,
                business_name=s.business_name,
                verification_status=s.verification_status.value,
                is_active=s.is_active,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except SupplierError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def submit_supplier_offer(
        self,
        info: strawberry.Info,
        supplier_id: strawberry.ID,
        product_id: strawberry.ID,
        pack_size: str,
        quoted_rate: Decimal,
        valid_from: date,
        valid_until: date,
        min_order_qty: int = 1,
    ) -> SupplierOfferResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            sup_uuid = _parse_uuid(supplier_id, "supplier_id")
            prod_uuid = _parse_uuid(product_id, "product_id")
            supplier_ids = await _resolve_supplier_ids(info.context["db"], actor)
            o = await svc_submit_offer(
                info.context["db"],
                actor=actor,
                supplier_id=sup_uuid,
                product_id=prod_uuid,
                pack_size=pack_size,
                quoted_rate=quoted_rate,
                valid_from=valid_from,
                valid_until=valid_until,
                min_order_qty=min_order_qty,
                user_supplier_ids=supplier_ids,
                ip_address=_client_ip(info),
            )
            return SupplierOfferType(
                id=strawberry.ID(str(o.id)),
                supplier_id=strawberry.ID(str(o.supplier_id)),
                product_id=strawberry.ID(str(o.product_id)),
                pack_size=o.pack_size,
                quoted_rate=o.quoted_rate,
                min_order_qty=o.min_order_qty,
                review_status=o.review_status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except SupplierError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def create_purchase_order(
        self,
        info: strawberry.Info,
        supplier_id: strawberry.ID,
        warehouse_id: strawberry.ID,
        items: list[PurchaseOrderItemInput],
    ) -> PurchaseOrderResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            sup_uuid = _parse_uuid(supplier_id, "supplier_id")
            wh_uuid = _parse_uuid(warehouse_id, "warehouse_id")
            parsed_items = [
                {
                    "product_id": _parse_uuid(i.product_id, "product_id"),
                    "ordered_qty": i.ordered_qty,
                    "unit_cost": i.unit_cost,
                    "free_qty": i.free_qty,
                    "discount_pct": i.discount_pct,
                    "tax_rate_pct": i.tax_rate_pct,
                }
                for i in items
            ]
            po = await svc_create_po(
                info.context["db"],
                actor=actor,
                supplier_id=sup_uuid,
                warehouse_id=wh_uuid,
                items=parsed_items,
                ip_address=_client_ip(info),
            )
            return PurchaseOrderType(
                id=strawberry.ID(str(po.id)),
                po_number=po.po_number,
                supplier_id=strawberry.ID(str(po.supplier_id)),
                warehouse_id=strawberry.ID(str(po.warehouse_id)),
                status=po.status.value,
                total_amount=po.total_amount,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ProcurementError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def receive_goods(
        self,
        info: strawberry.Info,
        supplier_id: strawberry.ID,
        warehouse_id: strawberry.ID,
        lines: list[GoodsReceiptLineInput],
        purchase_order_id: strawberry.ID | None = None,
    ) -> GoodsReceiptResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            sup_uuid = _parse_uuid(supplier_id, "supplier_id")
            wh_uuid = _parse_uuid(warehouse_id, "warehouse_id")
            po_uuid = _parse_uuid(purchase_order_id, "purchase_order_id") if purchase_order_id else None
            parsed_lines = [
                {
                    "product_id": _parse_uuid(ln.product_id, "product_id"),
                    "batch_number": ln.batch_number,
                    "expiry_date": ln.expiry_date,
                    "received_qty": ln.received_qty,
                    "accepted_qty": ln.accepted_qty,
                    "rejected_qty": ln.rejected_qty,
                    "free_qty": ln.free_qty,
                    "purchase_rate": ln.purchase_rate,
                    "mrp": ln.mrp,
                }
                for ln in lines
            ]
            grn = await svc_receive_goods(
                info.context["db"],
                actor=actor,
                supplier_id=sup_uuid,
                warehouse_id=wh_uuid,
                purchase_order_id=po_uuid,
                lines=parsed_lines,
                ip_address=_client_ip(info),
            )
            return GoodsReceiptType(
                id=strawberry.ID(str(grn.id)),
                grn_number=grn.grn_number,
                supplier_id=strawberry.ID(str(grn.supplier_id)),
                warehouse_id=strawberry.ID(str(grn.warehouse_id)),
                status=grn.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ProcurementError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def submit_purchase_order(self, info: strawberry.Info, po_id: strawberry.ID) -> PurchaseOrderResult:
        return await _po_transition(info, po_id, svc_submit_po)

    @strawberry.mutation
    async def approve_purchase_order(self, info: strawberry.Info, po_id: strawberry.ID) -> PurchaseOrderResult:
        return await _po_transition(info, po_id, svc_approve_po)

    @strawberry.mutation
    async def send_purchase_order_to_supplier(self, info: strawberry.Info, po_id: strawberry.ID) -> PurchaseOrderResult:
        return await _po_transition(info, po_id, svc_send_po)

    @strawberry.mutation
    async def close_purchase_order(self, info: strawberry.Info, po_id: strawberry.ID) -> PurchaseOrderResult:
        return await _po_transition(info, po_id, svc_close_po)

    @strawberry.mutation
    async def supplier_acknowledge_purchase_order(
        self,
        info: strawberry.Info,
        po_id: strawberry.ID,
        accept: bool,
        rejection_reason: str | None = None,
    ) -> PurchaseOrderResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            po_uuid = _parse_uuid(po_id, "po_id")
            supplier_ids = await _resolve_supplier_ids(info.context["db"], actor)
            po = await svc_ack_po(
                info.context["db"],
                actor=actor,
                po_id=po_uuid,
                accept=accept,
                rejection_reason=rejection_reason,
                user_supplier_ids=supplier_ids,
                ip_address=_client_ip(info),
            )
            return PurchaseOrderType(
                id=strawberry.ID(str(po.id)),
                po_number=po.po_number,
                supplier_id=strawberry.ID(str(po.supplier_id)),
                warehouse_id=strawberry.ID(str(po.warehouse_id)),
                status=po.status.value,
                total_amount=po.total_amount,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ProcurementError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def submit_purchase_invoice(
        self,
        info: strawberry.Info,
        supplier_id: strawberry.ID,
        supplier_invoice_number: str,
        invoice_date: date,
        subtotal: Decimal,
        grand_total: Decimal,
        purchase_order_id: strawberry.ID | None = None,
    ) -> MessageResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            sup_uuid = _parse_uuid(supplier_id, "supplier_id")
            po_uuid = _parse_uuid(purchase_order_id, "purchase_order_id") if purchase_order_id else None
            supplier_ids = await _resolve_supplier_ids(info.context["db"], actor)
            inv = await svc_submit_invoice(
                info.context["db"],
                actor=actor,
                supplier_id=sup_uuid,
                supplier_invoice_number=supplier_invoice_number,
                invoice_date=invoice_date,
                subtotal=subtotal,
                grand_total=grand_total,
                purchase_order_id=po_uuid,
                user_supplier_ids=supplier_ids,
                ip_address=_client_ip(info),
            )
            return MessagePayload(message=f"Purchase invoice {inv.supplier_invoice_number} recorded")
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ProcurementError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def adjust_stock(
        self, info: strawberry.Info, batch_id: strawberry.ID, quantity_delta: int, reason: str
    ) -> StockBatchResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            b = await svc_adjust_stock(
                info.context["db"],
                actor=actor,
                batch_id=_parse_uuid(batch_id, "batch_id"),
                quantity_delta=quantity_delta,
                reason=reason,
                ip_address=_client_ip(info),
            )
            return _to_batch_type(b)
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except InventoryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def record_damage(
        self, info: strawberry.Info, batch_id: strawberry.ID, damaged_qty: int, reason: str
    ) -> StockBatchResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            b = await svc_record_damage(
                info.context["db"],
                actor=actor,
                batch_id=_parse_uuid(batch_id, "batch_id"),
                damaged_qty=damaged_qty,
                reason=reason,
                ip_address=_client_ip(info),
            )
            return _to_batch_type(b)
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except InventoryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def quarantine_batch(
        self, info: strawberry.Info, batch_id: strawberry.ID, quarantine: bool, reason: str
    ) -> StockBatchResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            b = await svc_quarantine_batch(
                info.context["db"],
                actor=actor,
                batch_id=_parse_uuid(batch_id, "batch_id"),
                quarantine=quarantine,
                reason=reason,
                ip_address=_client_ip(info),
            )
            return _to_batch_type(b)
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except InventoryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def recall_batch(self, info: strawberry.Info, batch_id: strawberry.ID, reason: str) -> StockBatchResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            b = await svc_recall_batch(
                info.context["db"],
                actor=actor,
                batch_id=_parse_uuid(batch_id, "batch_id"),
                reason=reason,
                ip_address=_client_ip(info),
            )
            return _to_batch_type(b)
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except InventoryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def transfer_stock(
        self,
        info: strawberry.Info,
        source_batch_id: strawberry.ID,
        target_warehouse_id: strawberry.ID,
        quantity: int,
        reason: str,
    ) -> StockBatchResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            b = await svc_transfer_stock(
                info.context["db"],
                actor=actor,
                source_batch_id=_parse_uuid(source_batch_id, "source_batch_id"),
                target_warehouse_id=_parse_uuid(target_warehouse_id, "target_warehouse_id"),
                quantity=quantity,
                reason=reason,
                ip_address=_client_ip(info),
            )
            return _to_batch_type(b)
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except InventoryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def create_product(
        self,
        info: strawberry.Info,
        name: str,
        pack_size: str,
        sku_code: str | None = None,
        hsn_code: str | None = None,
        default_mrp: Decimal | None = None,
        default_trade_rate: Decimal | None = None,
    ) -> ProductResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            p = await svc_create_product(
                info.context["db"],
                actor=actor,
                name=name,
                pack_size=pack_size,
                sku_code=sku_code,
                hsn_code=hsn_code,
                default_mrp=default_mrp,
                default_trade_rate=default_trade_rate,
                ip_address=_client_ip(info),
            )
            return ProductType(
                id=strawberry.ID(str(p.id)),
                name=p.name,
                composition=p.composition,
                manufacturer=p.manufacturer,
                pack_size=p.pack_size,
                hsn_code=p.hsn_code,
                category=p.category,
                mrp=p.default_mrp,
                availability="OUT_OF_STOCK",
            )
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except CatalogError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def confirm_order(
        self, info: strawberry.Info, order_id: strawberry.ID, warehouse_id: strawberry.ID | None = None
    ) -> OrderResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            o = await svc_confirm_order(
                info.context["db"],
                actor=actor,
                order_id=_parse_uuid(order_id, "order_id"),
                warehouse_id=_parse_uuid(warehouse_id, "warehouse_id") if warehouse_id else None,
                ip_address=_client_ip(info),
            )
            return OrderType(
                id=strawberry.ID(str(o.id)),
                order_number=o.order_number,
                shopkeeper_id=strawberry.ID(str(o.shopkeeper_id)),
                status=o.status.value,
                net_amount=o.net_amount,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except WarehouseError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def verify_picking(
        self, info: strawberry.Info, order_id: strawberry.ID, picked_items: list[PickedItemInput]
    ) -> OrderResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            o = await svc_verify_picking(
                info.context["db"],
                actor=actor,
                order_id=_parse_uuid(order_id, "order_id"),
                picked_items=[
                    {
                        "order_item_id": _parse_uuid(p.order_item_id, "order_item_id"),
                        "picked_quantity": p.picked_quantity,
                        "short_pick_reason": p.short_pick_reason,
                    }
                    for p in picked_items
                ],
                ip_address=_client_ip(info),
            )
            return OrderType(
                id=strawberry.ID(str(o.id)),
                order_number=o.order_number,
                shopkeeper_id=strawberry.ID(str(o.shopkeeper_id)),
                status=o.status.value,
                net_amount=o.net_amount,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except WarehouseError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def pack_order(
        self, info: strawberry.Info, order_id: strawberry.ID, total_cartons: int = 1
    ) -> OrderResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            o = await svc_pack_order(
                info.context["db"],
                actor=actor,
                order_id=_parse_uuid(order_id, "order_id"),
                total_cartons=total_cartons,
                ip_address=_client_ip(info),
            )
            return OrderType(
                id=strawberry.ID(str(o.id)),
                order_number=o.order_number,
                shopkeeper_id=strawberry.ID(str(o.shopkeeper_id)),
                status=o.status.value,
                net_amount=o.net_amount,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except WarehouseError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def generate_delivery_challan(
        self,
        info: strawberry.Info,
        order_id: strawberry.ID,
        total_cartons: int = 1,
        transporter_name: str | None = None,
        vehicle_number: str | None = None,
    ) -> DeliveryChallanResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            dc = await svc_generate_challan(
                info.context["db"],
                actor=actor,
                order_id=_parse_uuid(order_id, "order_id"),
                total_cartons=total_cartons,
                transporter_name=transporter_name,
                vehicle_number=vehicle_number,
                ip_address=_client_ip(info),
            )
            return DeliveryChallanType(
                id=strawberry.ID(str(dc.id)),
                challan_number=dc.challan_number,
                order_id=strawberry.ID(str(dc.order_id)),
                total_cartons=dc.total_cartons,
                status=dc.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except WarehouseError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def review_chemist(
        self,
        info: strawberry.Info,
        profile_id: strawberry.ID,
        approve: bool,
        rejection_reason: str | None = None,
    ) -> MessageResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            prof = await svc_review_chemist(
                info.context["db"],
                actor=actor,
                profile_id=_parse_uuid(profile_id, "profile_id"),
                approve=approve,
                rejection_reason=rejection_reason,
                ip_address=_client_ip(info),
            )
            return MessagePayload(message=f"Chemist {prof.shop_name} status: {prof.verification_status.value}")
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ChemistError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def update_chemist_credit_limit(
        self,
        info: strawberry.Info,
        profile_id: strawberry.ID,
        credit_limit: Decimal,
        reason: str,
    ) -> MessageResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            prof = await svc_update_credit_limit(
                info.context["db"],
                actor=actor,
                profile_id=_parse_uuid(profile_id, "profile_id"),
                credit_limit=credit_limit,
                reason=reason,
                ip_address=_client_ip(info),
            )
            return MessagePayload(message=f"Credit limit updated to {prof.credit_limit}")
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ChemistError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def place_order(
        self,
        info: strawberry.Info,
        lines: list[OrderLineGqlInput],
        idempotency_key: str | None = None,
        remarks: str | None = None,
    ) -> OrderResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            parsed_lines = [
                SvcOrderLineInput(product_id=_parse_uuid(ln.product_id, "product_id"), quantity=ln.quantity)
                for ln in lines
            ]
            o = await svc_place_order(
                info.context["db"],
                actor=actor,
                lines=parsed_lines,
                idempotency_key=idempotency_key,
                remarks=remarks,
                ip_address=_client_ip(info),
            )
            return OrderType(
                id=strawberry.ID(str(o.id)),
                order_number=o.order_number,
                shopkeeper_id=strawberry.ID(str(o.shopkeeper_id)),
                status=o.status.value,
                net_amount=o.net_amount,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except (ShopkeeperNotApprovedError, CreditLimitExceededError) as exc:
            return AuthErrorType(code="POLICY_DENIED", message=str(exc))
        except OrderError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def create_invoice_return(
        self,
        info: strawberry.Info,
        invoice_id: strawberry.ID,
        reason: str,
        items: list[ReturnItemInput],
    ) -> InvoiceReturnResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            ret, cn = await svc_create_invoice_return(
                info.context["db"],
                actor=actor,
                invoice_id=_parse_uuid(invoice_id, "invoice_id"),
                reason=reason,
                items=[
                    {"invoice_line_id": _parse_uuid(i.invoice_line_id, "invoice_line_id"), "quantity": i.quantity}
                    for i in items
                ],
                ip_address=_client_ip(info),
            )
            return InvoiceReturnType(
                id=strawberry.ID(str(ret.id)),
                return_number=ret.return_number,
                credit_note_number=cn.credit_note_number,
                restock_status=ret.restock_status.value,
                grand_refund=ret.grand_refund,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except ReturnsError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def generate_invoice(self, info: strawberry.Info, order_id: strawberry.ID) -> InvoiceResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            inv = await svc_generate_invoice(
                info.context["db"],
                order_id=_parse_uuid(order_id, "order_id"),
                generated_by=actor.id,
                actor_role=actor.role.value if hasattr(actor.role, "value") else str(actor.role),
            )
            return InvoiceType(
                id=strawberry.ID(str(inv.id)),
                invoice_number=inv.invoice_number,
                order_id=strawberry.ID(str(inv.order_id)) if inv.order_id else None,
                shopkeeper_id=strawberry.ID(str(inv.shopkeeper_id)),
                grand_total=inv.grand_total,
                status=inv.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except InvoiceError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def record_payment(
        self,
        info: strawberry.Info,
        shopkeeper_profile_id: strawberry.ID,
        amount: Decimal,
        payment_method: str,
        reference_number: str | None = None,
        idempotency_key: str | None = None,
    ) -> MessageResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            pay = await svc_record_payment(
                info.context["db"],
                shopkeeper_profile_id=_parse_uuid(shopkeeper_profile_id, "shopkeeper_profile_id"),
                amount=amount,
                payment_method=payment_method,
                reference_number=reference_number,
                idempotency_key=idempotency_key,
                recorded_by=actor.id,
                actor_role=actor.role.value if hasattr(actor.role, "value") else str(actor.role),
            )
            return MessagePayload(message=f"Payment {pay.payment_number} recorded")
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except LedgerError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def assign_delivery(
        self,
        info: strawberry.Info,
        order_id: strawberry.ID,
        delivery_boy_id: strawberry.ID,
    ) -> DeliveryResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            d = await svc_assign_delivery(
                info.context["db"],
                actor=actor,
                order_id=_parse_uuid(order_id, "order_id"),
                delivery_boy_id=_parse_uuid(delivery_boy_id, "delivery_boy_id"),
                ip_address=_client_ip(info),
            )
            return DeliveryAssignmentType(
                id=strawberry.ID(str(d.id)),
                order_id=strawberry.ID(str(d.order_id)),
                delivery_boy_id=strawberry.ID(str(d.delivery_boy_id)),
                status=d.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except DeliveryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def confirm_delivery_pickup(self, info: strawberry.Info, assignment_id: strawberry.ID) -> DeliveryResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            d = await svc_confirm_pickup(
                info.context["db"],
                actor=actor,
                assignment_id=_parse_uuid(assignment_id, "assignment_id"),
                ip_address=_client_ip(info),
            )
            return DeliveryAssignmentType(
                id=strawberry.ID(str(d.id)),
                order_id=strawberry.ID(str(d.order_id)),
                delivery_boy_id=strawberry.ID(str(d.delivery_boy_id)),
                status=d.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except DeliveryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def update_delivery_status(
        self, info: strawberry.Info, assignment_id: strawberry.ID, status: str
    ) -> DeliveryResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            d = await svc_update_delivery_status(
                info.context["db"],
                actor=actor,
                assignment_id=_parse_uuid(assignment_id, "assignment_id"),
                status=DeliveryStatus(status),
                ip_address=_client_ip(info),
            )
            return DeliveryAssignmentType(
                id=strawberry.ID(str(d.id)),
                order_id=strawberry.ID(str(d.order_id)),
                delivery_boy_id=strawberry.ID(str(d.delivery_boy_id)),
                status=d.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except DeliveryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def submit_proof_of_delivery(
        self,
        info: strawberry.Info,
        assignment_id: strawberry.ID,
        evidence_type: str,
        document_id: strawberry.ID,
        recipient_name: str,
    ) -> MessageResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            pod = await svc_submit_pod(
                info.context["db"],
                actor=actor,
                assignment_id=_parse_uuid(assignment_id, "assignment_id"),
                evidence_type=PodEvidenceType(evidence_type),
                document_id=_parse_uuid(document_id, "document_id"),
                recipient_name=recipient_name,
                ip_address=_client_ip(info),
            )
            return MessagePayload(message=f"POD {pod.id} recorded")
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except DeliveryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


    @strawberry.mutation
    async def mark_delivery_failed(
        self,
        info: strawberry.Info,
        assignment_id: strawberry.ID,
        failure_reason: str,
        disposition_action: str = "REATTEMPT_SCHEDULED",
    ) -> DeliveryResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            d = await svc_mark_delivery_failed(
                info.context["db"],
                actor=actor,
                assignment_id=_parse_uuid(assignment_id, "assignment_id"),
                failure_reason=failure_reason,
                disposition_action=disposition_action,
                ip_address=_client_ip(info),
            )
            return DeliveryAssignmentType(
                id=strawberry.ID(str(d.id)),
                order_id=strawberry.ID(str(d.order_id)),
                delivery_boy_id=strawberry.ID(str(d.delivery_boy_id)),
                status=d.status.value,
            )
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except PermissionDeniedError as exc:
            return AuthErrorType(code="FORBIDDEN", message=exc.message)
        except DeliveryError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)

    @strawberry.mutation
    async def mark_notification_read(self, info: strawberry.Info, notification_id: strawberry.ID) -> MessageResult:
        actor = info.context.get("user")
        if not actor:
            return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
        try:
            await svc_mark_notification_read(
                info.context["db"],
                user_id=actor.id,
                notification_id=_parse_uuid(notification_id, "notification_id"),
            )
            return MessagePayload(message="Notification marked as read")
        except ValueError as exc:
            return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
        except NotificationError as exc:
            return AuthErrorType(code=exc.code, message=exc.message)


def _to_batch_type(b: StockBatch) -> StockBatchType:
    return StockBatchType(
        id=strawberry.ID(str(b.id)),
        product_id=strawberry.ID(str(b.product_id)),
        warehouse_id=strawberry.ID(str(b.warehouse_id)) if b.warehouse_id else None,
        batch_number=b.batch_number,
        expiry_date=b.expiry_date,
        quantity_available=b.quantity_available,
        quantity_reserved=b.quantity_reserved,
        quality_status=b.quality_status.value,
    )


async def _po_transition(info: strawberry.Info, po_id: strawberry.ID, fn) -> PurchaseOrderResult:
    actor = info.context.get("user")
    if not actor:
        return AuthErrorType(code="UNAUTHENTICATED", message="Authentication required")
    try:
        po_uuid = _parse_uuid(po_id, "po_id")
        po = await fn(info.context["db"], actor=actor, po_id=po_uuid, ip_address=_client_ip(info))
        return PurchaseOrderType(
            id=strawberry.ID(str(po.id)),
            po_number=po.po_number,
            supplier_id=strawberry.ID(str(po.supplier_id)),
            warehouse_id=strawberry.ID(str(po.warehouse_id)),
            status=po.status.value,
            total_amount=po.total_amount,
        )
    except ValueError as exc:
        return AuthErrorType(code="VALIDATION_ERROR", message=str(exc))
    except PermissionDeniedError as exc:
        return AuthErrorType(code="FORBIDDEN", message=exc.message)
    except ProcurementError as exc:
        return AuthErrorType(code=exc.code, message=exc.message)


@strawberry.type
class Subscription:
    @strawberry.subscription
    async def warehouse_alerts(self, info: strawberry.Info) -> AsyncGenerator[DomainEventType, None]:
        bus = get_event_bus()
        async for evt in bus.subscribe("LOW_STOCK", "EXPIRY_WARNING"):
            yield DomainEventType(
                event_type=evt.event_type,
                entity_id=str(evt.payload.get("entity_id", "")),
                message=str(evt.payload.get("message", evt.event_type)),
            )

    @strawberry.subscription
    async def order_events(self, info: strawberry.Info) -> AsyncGenerator[DomainEventType, None]:
        bus = get_event_bus()
        async for evt in bus.subscribe("ORDER_PLACED", "ORDER_CONFIRMED", "ORDER_PACKED", "ORDER_DELIVERED"):
            yield DomainEventType(
                event_type=evt.event_type,
                entity_id=str(evt.payload.get("order_id", "")),
                message=str(evt.payload.get("message", evt.event_type)),
            )


schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    subscription=Subscription,
    extensions=[
        lambda: QueryDepthLimiter(max_depth=10),
        lambda: MaxTokensLimiter(max_token_count=1000),
    ],
)
graphql_router = GraphQLRouter(
    schema,
    context_getter=get_context,
    graphql_ide="graphiql" if settings.environment.lower() != "production" else None,
)
