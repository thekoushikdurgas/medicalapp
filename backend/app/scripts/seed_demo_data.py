"""Seed local/dev users and sample catalogue rows for Browser QA (not production)."""
from __future__ import annotations

import asyncio
import os
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

from sqlalchemy import select

from app.core.security import hash_password
from app.db.models import (
    ActorType,
    AdvancePayment,
    AuditEvent,
    Category,
    ChallanReturn,
    ChallanStatus,
    CreditNote,
    DeliveryAssignment,
    DeliveryChallan,
    DeliveryStatus,
    DocumentMetadata,
    GoodsReceipt,
    GoodsReceiptStatus,
    Invoice,
    InvoiceReturn,
    InvoiceStatus,
    Manufacturer,
    Notification,
    Order,
    OrderItem,
    OrderStatus,
    Payment,
    PaymentMethod,
    PaymentStatus,
    CustomerLedgerEntry,
    LedgerDirection,
    PodEvidenceType,
    Product,
    ProofOfDelivery,
    PurchaseOrder,
    PurchaseOrderStatus,
    ReturnDispositionStatus,
    Scheme,
    SchemeType,
    ShopkeeperProfile,
    ShopkeeperStatus,
    StockBatch,
    StockMovement,
    Supplier,
    SupplierStatus,
    SystemConfig,
    TaxConfiguration,
    User,
    UserRole,
    Warehouse,
)
from app.db.session import AsyncSessionLocal

PASSWORD = os.environ.get("SEED_PASSWORD", "ChangeMe-Local-Only-12")
UTC = timezone.utc


async def upsert_user(db, *, email: str, phone: str, full_name: str, role: UserRole) -> User:
    existing = (
        await db.execute(select(User).where((User.email == email) | (User.phone == phone)))
    ).scalar_one_or_none()
    if existing:
        existing.full_name = full_name
        existing.role = role
        existing.is_active = True
        existing.password_hash = hash_password(PASSWORD)
        return existing
    user = User(
        email=email,
        phone=phone,
        full_name=full_name,
        role=role,
        password_hash=hash_password(PASSWORD),
        is_active=True,
    )
    db.add(user)
    await db.flush()
    return user


async def main() -> None:
    async with AsyncSessionLocal() as db:
        sa = await upsert_user(
            db,
            email="superadmin@pharmacyfantasy.local",
            phone="+919900000001",
            full_name="Super Admin",
            role=UserRole.SUPER_ADMIN,
        )
        admin = await upsert_user(
            db,
            email="opsadmin@pharmacyfantasy.local",
            phone="+919900000002",
            full_name="Ops Admin",
            role=UserRole.ADMIN,
        )
        warehouse = await upsert_user(
            db,
            email="warehouse@pharmacyfantasy.local",
            phone="+919900000003",
            full_name="Warehouse Lead",
            role=UserRole.WAREHOUSE,
        )
        delivery = await upsert_user(
            db,
            email="delivery@pharmacyfantasy.local",
            phone="+919900000004",
            full_name="Delivery Rider",
            role=UserRole.DELIVERY,
        )
        chemist_user = await upsert_user(
            db,
            email="chemist@pharmacyfantasy.local",
            phone="+919900000005",
            full_name="Ma Tara Owner",
            role=UserRole.SHOPKEEPER,
        )

        wh = (await db.execute(select(Warehouse).limit(1))).scalar_one_or_none()
        if wh is None:
            wh = Warehouse(code="WH-DGP-01", name="Durgapur Central Warehouse", is_active=True)
            db.add(wh)
            await db.flush()

        profile = (
            await db.execute(
                select(ShopkeeperProfile).where(ShopkeeperProfile.user_id == chemist_user.id)
            )
        ).scalar_one_or_none()
        if profile is None:
            profile = ShopkeeperProfile(
                user_id=chemist_user.id,
                shop_name="Ma Tara Pharmacy",
                shop_address="City Centre, Durgapur, West Bengal",
                area="Durgapur",
                city="Durgapur",
                state="West Bengal",
                state_code="19",
                pincode="713216",
                gstin="19AABCT1332L1Z0",
                drug_license_no="WB-DL-1001",
                credit_limit=Decimal("100000.00"),
                outstanding_balance=Decimal("12500.00"),
                verification_status=ShopkeeperStatus.APPROVED,
                verified_by=admin.id,
            )
            db.add(profile)

        pending_user = await upsert_user(
            db,
            email="pending.chemist@pharmacyfantasy.local",
            phone="+919900000006",
            full_name="Pending Chemist",
            role=UserRole.SHOPKEEPER,
        )
        pending_profile = (
            await db.execute(
                select(ShopkeeperProfile).where(ShopkeeperProfile.user_id == pending_user.id)
            )
        ).scalar_one_or_none()
        if pending_profile is None:
            db.add(
                ShopkeeperProfile(
                    user_id=pending_user.id,
                    shop_name="Seva Kendra Chemists",
                    shop_address="Benachity, Durgapur",
                    area="Benachity",
                    credit_limit=Decimal("0.00"),
                    outstanding_balance=Decimal("0.00"),
                    verification_status=ShopkeeperStatus.PENDING,
                )
            )

        products = (await db.execute(select(Product).limit(3))).scalars().all()
        if not products:
            samples = [
                ("Augmentin 625", "Amoxicillin + Clavulanic Acid", "GSK", "Strip of 10", "30049099", "ANTIBIOTIC"),
                ("Dolo 650", "Paracetamol", "Micro Labs", "Strip of 15", "30049069", "ANALGESIC"),
                ("Pantocid 40", "Pantoprazole", "Sun Pharma", "Strip of 15", "30049039", "GASTRO"),
            ]
            for name, composition, manufacturer, pack, hsn, category in samples:
                p = Product(
                    name=name,
                    composition=composition,
                    manufacturer=manufacturer,
                    pack_size=pack,
                    hsn_code=hsn,
                    category=category,
                    default_mrp=Decimal("120.00"),
                    is_active=True,
                )
                db.add(p)
                await db.flush()
                db.add(
                    StockBatch(
                        product_id=p.id,
                        warehouse_id=wh.id,
                        batch_number=f"BATCH-{name[:4].upper()}-01",
                        expiry_date=date.today() + timedelta(days=365),
                        purchase_rate=Decimal("70.00"),
                        mrp=Decimal("120.00"),
                        quantity_received=100,
                        quantity_available=80,
                        quantity_reserved=0,
                    )
                )

        # Shared-screen support: notifications + activity (audit) for ops admin and chemist
        existing_notif = (
            await db.execute(
                select(Notification).where(Notification.recipient_user_id == admin.id).limit(1)
            )
        ).scalar_one_or_none()
        if existing_notif is None:
            now = datetime.now(UTC)
            seeds = [
                (
                    admin,
                    "ORDERS",
                    "Pending chemist verification",
                    "Seva Kendra Chemists submitted registration and awaits ops review.",
                    False,
                ),
                (
                    admin,
                    "INVENTORY",
                    "Low stock: Dolo 650",
                    "Available quantity dropped below reorder threshold in WH-DGP-01.",
                    False,
                ),
                (
                    admin,
                    "SYSTEM",
                    "Nightly reconciliation complete",
                    "Ledger and invoice totals matched for the previous business day.",
                    True,
                ),
                (
                    chemist_user,
                    "ORDERS",
                    "Order confirmed",
                    "Your recent order was accepted and is queued for FEFO allocation.",
                    False,
                ),
                (
                    pending_user,
                    "AUTH",
                    "Complete phone verification",
                    "Enter verification code 482913 on the OTP screen to confirm your contact number.",
                    False,
                ),
            ]
            for recipient, category, title, body, is_read in seeds:
                db.add(
                    Notification(
                        recipient_user_id=recipient.id,
                        category=category,
                        title=title,
                        body=body,
                        channel="IN_APP",
                        is_read=is_read,
                        read_at=now if is_read else None,
                    )
                )

        existing_audit = (
            await db.execute(
                select(AuditEvent).where(AuditEvent.action == "auth.contact_otp_issued").limit(1)
            )
        ).scalar_one_or_none()
        if existing_audit is None:
            now = datetime.now(UTC)
            db.add(
                AuditEvent(
                    actor_type=ActorType.INTERNAL_USER,
                    actor_id=pending_user.id,
                    actor_role=UserRole.SHOPKEEPER.value,
                    action="auth.contact_otp_issued",
                    entity_type="auth",
                    entity_id=str(pending_user.id),
                    after_state={"code": "482913", "phone": pending_user.phone},
                    occurred_at=now,
                )
            )
            for action, entity_type, entity_id, reason in [
                ("auth.login_success", "auth", str(admin.id), "Seeded browser QA login trail"),
                ("chemist.profile_created", "shopkeeper_profile", str(pending_user.id), "Pending registration received"),
                ("inventory.low_stock_alert", "product", "Dolo 650", "Seeded inventory alert for activity timeline"),
            ]:
                db.add(
                    AuditEvent(
                        actor_type=ActorType.INTERNAL_USER,
                        actor_id=admin.id,
                        actor_role=UserRole.ADMIN.value,
                        action=action,
                        entity_type=entity_type,
                        entity_id=entity_id,
                        reason=reason,
                        occurred_at=now,
                    )
                )

        # --- Super Admin wave: warehouses, tax, config, supplier, PO, order, invoice, payment, delivery ---
        wh.is_default = True
        wh.city = wh.city or "Durgapur"
        wh.state = wh.state or "West Bengal"
        wh.gstin = wh.gstin or "19AABCT1332L1ZA"
        wh2 = (
            await db.execute(select(Warehouse).where(Warehouse.code == "WH-ASN-01"))
        ).scalar_one_or_none()
        if wh2 is None:
            wh2 = Warehouse(
                code="WH-ASN-01",
                name="Asansol Branch Warehouse",
                city="Asansol",
                state="West Bengal",
                state_code="19",
                gstin="19AABCT1332L1ZB",
                is_default=False,
                is_active=True,
            )
            db.add(wh2)
            await db.flush()

        tax = (
            await db.execute(select(TaxConfiguration).where(TaxConfiguration.name == "GST 12% Pharma"))
        ).scalar_one_or_none()
        if tax is None:
            db.add(
                TaxConfiguration(
                    name="GST 12% Pharma",
                    hsn_code="3004",
                    cgst_rate=Decimal("6.00"),
                    sgst_rate=Decimal("6.00"),
                    igst_rate=Decimal("12.00"),
                    cess_rate=Decimal("0.00"),
                    effective_from=date.today() - timedelta(days=365),
                    is_active=True,
                    created_by=sa.id,
                )
            )
            db.add(
                TaxConfiguration(
                    name="GST 5% Essential",
                    hsn_code="3003",
                    cgst_rate=Decimal("2.50"),
                    sgst_rate=Decimal("2.50"),
                    igst_rate=Decimal("5.00"),
                    cess_rate=Decimal("0.00"),
                    effective_from=date.today() - timedelta(days=180),
                    is_active=True,
                    created_by=sa.id,
                )
            )

        cfg = (
            await db.execute(select(SystemConfig).where(SystemConfig.config_key == "ordering.enabled"))
        ).scalar_one_or_none()
        if cfg is None:
            for key, value, desc, sensitive in [
                ("ordering.enabled", {"value": True}, "Allow chemist order placement", False),
                ("fefo.enforced", {"value": True}, "Allocate earliest valid expiry first", False),
                ("session.max_hours", {"value": 8}, "Access token session budget hours", False),
                ("integrations.payment_gateway", {"provider": "none"}, "Payment gateway (sensitive placeholder)", True),
            ]:
                db.add(
                    SystemConfig(
                        config_key=key,
                        config_value=value,
                        description=desc,
                        is_sensitive=sensitive,
                        updated_by=sa.id,
                    )
                )

        supplier = (
            await db.execute(select(Supplier).where(Supplier.code == "SUP-MEDLIFE"))
        ).scalar_one_or_none()
        if supplier is None:
            supplier = Supplier(
                code="SUP-MEDLIFE",
                business_name="MedLife Distributors",
                contact_name="Procurement Desk",
                email="orders@medlife.example",
                phone="+919911112222",
                city="Kolkata",
                state="West Bengal",
                state_code="19",
                gstin="19AABCM1234L1Z9",
                verification_status=SupplierStatus.APPROVED,
                verified_by=sa.id,
                verified_at=datetime.now(UTC),
                is_active=True,
            )
            db.add(supplier)
            await db.flush()

        po = (
            await db.execute(select(PurchaseOrder).where(PurchaseOrder.po_number == "PO-SEED-001"))
        ).scalar_one_or_none()
        if po is None:
            db.add(
                PurchaseOrder(
                    po_number="PO-SEED-001",
                    supplier_id=supplier.id,
                    warehouse_id=wh.id,
                    status=PurchaseOrderStatus.SENT_TO_SUPPLIER,
                    subtotal=Decimal("25000.00"),
                    tax_amount=Decimal("3000.00"),
                    total_amount=Decimal("28000.00"),
                    expected_delivery_date=date.today() + timedelta(days=7),
                    notes="Seed PO for Super Admin purchase analytics",
                    created_by=sa.id,
                    approved_by=sa.id,
                    approved_at=datetime.now(UTC),
                    sent_at=datetime.now(UTC),
                )
            )

        profile = (
            await db.execute(
                select(ShopkeeperProfile).where(ShopkeeperProfile.user_id == chemist_user.id)
            )
        ).scalar_one()
        products = list((await db.execute(select(Product).limit(3))).scalars().all())
        if products:
            near = (
                await db.execute(
                    select(StockBatch).where(StockBatch.batch_number == "BATCH-NEAR-01")
                )
            ).scalar_one_or_none()
            if near is None:
                db.add(
                    StockBatch(
                        product_id=products[0].id,
                        warehouse_id=wh.id,
                        batch_number="BATCH-NEAR-01",
                        expiry_date=date.today() + timedelta(days=20),
                        purchase_rate=Decimal("65.00"),
                        mrp=Decimal("110.00"),
                        quantity_received=40,
                        quantity_available=18,
                        quantity_reserved=0,
                    )
                )

        order = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-001"))
        ).scalar_one_or_none()
        if order is None:
            now = datetime.now(UTC)
            order = Order(
                order_number="ORD-SEED-001",
                shopkeeper_id=chemist_user.id,
                shopkeeper_profile_id=profile.id,
                warehouse_id=wh.id,
                confirmed_by=admin.id,
                status=OrderStatus.DISPATCHED,
                total_amount=Decimal("4500.00"),
                discount_amount=Decimal("0.00"),
                gst_amount=Decimal("540.00"),
                net_amount=Decimal("5040.00"),
                placed_at=now - timedelta(hours=6),
                confirmed_at=now - timedelta(hours=5),
                packed_at=now - timedelta(hours=3),
                dispatched_at=now - timedelta(hours=2),
            )
            db.add(order)
            await db.flush()
            pending_order = Order(
                order_number="ORD-SEED-002",
                shopkeeper_id=chemist_user.id,
                shopkeeper_profile_id=profile.id,
                warehouse_id=wh.id,
                status=OrderStatus.PLACED,
                total_amount=Decimal("1800.00"),
                gst_amount=Decimal("216.00"),
                net_amount=Decimal("2016.00"),
                placed_at=now - timedelta(minutes=40),
            )
            db.add(pending_order)
            await db.flush()
            db.add(
                DeliveryAssignment(
                    order_id=order.id,
                    delivery_boy_id=delivery.id,
                    assigned_by=admin.id,
                    run_sequence=1,
                    status=DeliveryStatus.IN_TRANSIT,
                    assigned_at=now - timedelta(hours=2),
                    picked_up_at=now - timedelta(hours=1),
                    in_transit_at=now - timedelta(minutes=50),
                )
            )
            inv = Invoice(
                order_id=order.id,
                shopkeeper_id=chemist_user.id,
                shopkeeper_profile_id=profile.id,
                warehouse_id=wh.id,
                invoice_number="INV-SEED-001",
                invoice_date=date.today(),
                status=InvoiceStatus.PARTIALLY_PAID,
                seller_snapshot={"name": "Pharmacy Fantasy", "gstin": wh.gstin},
                buyer_snapshot={"name": profile.shop_name, "gstin": profile.gstin},
                subtotal=Decimal("4500.00"),
                total_discount=Decimal("0.00"),
                taxable_value=Decimal("4500.00"),
                total_cgst=Decimal("270.00"),
                total_sgst=Decimal("270.00"),
                total_igst=Decimal("0.00"),
                grand_total=Decimal("5040.00"),
                posted_by=admin.id,
                posted_at=now - timedelta(hours=3),
            )
            db.add(inv)
            await db.flush()
            db.add(
                Payment(
                    payment_number="PAY-SEED-001",
                    shopkeeper_id=chemist_user.id,
                    shopkeeper_profile_id=profile.id,
                    amount=Decimal("2000.00"),
                    payment_method=PaymentMethod.UPI,
                    status=PaymentStatus.VERIFIED,
                    reference_no="UPI-SEED-9988",
                    notes="Partial collection against INV-SEED-001",
                    recorded_by=delivery.id,
                    paid_at=now - timedelta(hours=1),
                )
            )

        # --- Warehouse Staff wave: categories, manufacturers, GRN, movements, challan, returns, credit note ---
        for cat_name, order in [
            ("ANTIBIOTIC", 10),
            ("ANALGESIC", 20),
            ("GASTRO", 30),
            ("GENERAL", 100),
        ]:
            exists_cat = (
                await db.execute(select(Category).where(Category.name == cat_name))
            ).scalar_one_or_none()
            if exists_cat is None:
                db.add(Category(name=cat_name, display_order=order, is_active=True))

        for mfr_name, code in [
            ("GSK", "GSK"),
            ("Micro Labs", "MICRO"),
            ("Sun Pharma", "SUN"),
        ]:
            exists_mfr = (
                await db.execute(select(Manufacturer).where(Manufacturer.name == mfr_name))
            ).scalar_one_or_none()
            if exists_mfr is None:
                db.add(Manufacturer(name=mfr_name, short_code=code, country="India", is_active=True))

        supplier = (
            await db.execute(select(Supplier).where(Supplier.code == "SUP-MEDLIFE"))
        ).scalar_one_or_none()
        products = list((await db.execute(select(Product).limit(3))).scalars().all())
        profile = (
            await db.execute(
                select(ShopkeeperProfile).where(ShopkeeperProfile.user_id == chemist_user.id)
            )
        ).scalar_one()
        order = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-001"))
        ).scalar_one_or_none()
        pending_order = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-002"))
        ).scalar_one_or_none()
        inv = (
            await db.execute(select(Invoice).where(Invoice.invoice_number == "INV-SEED-001"))
        ).scalar_one_or_none()
        batches = list((await db.execute(select(StockBatch).limit(5))).scalars().all())

        if pending_order and products:
            item_exists = (
                await db.execute(
                    select(OrderItem).where(OrderItem.order_id == pending_order.id).limit(1)
                )
            ).scalar_one_or_none()
            if item_exists is None:
                db.add(
                    OrderItem(
                        order_id=pending_order.id,
                        product_id=products[0].id,
                        quantity=5,
                        unit_rate=Decimal("70.00"),
                        taxable_value=Decimal("350.00"),
                        tax_rate_cgst=Decimal("6.00"),
                        tax_rate_sgst=Decimal("6.00"),
                        cgst_amount=Decimal("21.00"),
                        sgst_amount=Decimal("21.00"),
                    )
                )

        picking = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-003"))
        ).scalar_one_or_none()
        if picking is None and products:
            now = datetime.now(UTC)
            picking = Order(
                order_number="ORD-SEED-003",
                shopkeeper_id=chemist_user.id,
                shopkeeper_profile_id=profile.id,
                warehouse_id=wh.id,
                confirmed_by=warehouse.id,
                status=OrderStatus.PICKING,
                total_amount=Decimal("900.00"),
                gst_amount=Decimal("108.00"),
                net_amount=Decimal("1008.00"),
                placed_at=now - timedelta(hours=2),
                confirmed_at=now - timedelta(hours=1),
            )
            db.add(picking)
            await db.flush()
            db.add(
                OrderItem(
                    order_id=picking.id,
                    product_id=products[min(1, len(products) - 1)].id,
                    quantity=3,
                    picked_quantity=3,
                    unit_rate=Decimal("80.00"),
                    taxable_value=Decimal("240.00"),
                    tax_rate_cgst=Decimal("6.00"),
                    tax_rate_sgst=Decimal("6.00"),
                    cgst_amount=Decimal("14.40"),
                    sgst_amount=Decimal("14.40"),
                )
            )

        packed = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-004"))
        ).scalar_one_or_none()
        if packed is None and products:
            now = datetime.now(UTC)
            packed = Order(
                order_number="ORD-SEED-004",
                shopkeeper_id=chemist_user.id,
                shopkeeper_profile_id=profile.id,
                warehouse_id=wh.id,
                confirmed_by=warehouse.id,
                status=OrderStatus.PACKED,
                total_amount=Decimal("1200.00"),
                gst_amount=Decimal("144.00"),
                net_amount=Decimal("1344.00"),
                placed_at=now - timedelta(hours=5),
                confirmed_at=now - timedelta(hours=4),
                packed_at=now - timedelta(hours=1),
            )
            db.add(packed)
            await db.flush()
            db.add(
                OrderItem(
                    order_id=packed.id,
                    product_id=products[min(2, len(products) - 1)].id,
                    quantity=4,
                    picked_quantity=4,
                    unit_rate=Decimal("75.00"),
                    taxable_value=Decimal("300.00"),
                    tax_rate_cgst=Decimal("6.00"),
                    tax_rate_sgst=Decimal("6.00"),
                    cgst_amount=Decimal("18.00"),
                    sgst_amount=Decimal("18.00"),
                )
            )

        if supplier:
            grn = (
                await db.execute(
                    select(GoodsReceipt).where(GoodsReceipt.grn_number == "GRN-SEED-001")
                )
            ).scalar_one_or_none()
            if grn is None:
                po = (
                    await db.execute(
                        select(PurchaseOrder).where(PurchaseOrder.po_number == "PO-SEED-001")
                    )
                ).scalar_one_or_none()
                db.add(
                    GoodsReceipt(
                        grn_number="GRN-SEED-001",
                        purchase_order_id=po.id if po else None,
                        supplier_id=supplier.id,
                        warehouse_id=wh.id,
                        status=GoodsReceiptStatus.POSTED,
                        notes="Seed GRN for warehouse inward",
                        inspected_by=warehouse.id,
                        posted_by=warehouse.id,
                        posted_at=datetime.now(UTC) - timedelta(days=1),
                    )
                )

        if batches:
            mov = (
                await db.execute(
                    select(StockMovement)
                    .where(StockMovement.reference_type == "SEED")
                    .limit(1)
                )
            ).scalar_one_or_none()
            if mov is None:
                for i, batch in enumerate(batches[:3]):
                    db.add(
                        StockMovement(
                            stock_batch_id=batch.id,
                            warehouse_id=batch.warehouse_id or wh.id,
                            movement_type="ADJUSTMENT" if i else "RECEIPT",
                            quantity_delta=-2 if i else 80,
                            before_qty=batch.quantity_available + (2 if i else 0),
                            after_qty=batch.quantity_available,
                            reference_type="SEED",
                            reason="Warehouse seed movement for WH-21",
                            created_by=warehouse.id,
                        )
                    )

        if order and batches:
            challan = (
                await db.execute(
                    select(DeliveryChallan).where(DeliveryChallan.challan_number == "CHL-SEED-001")
                )
            ).scalar_one_or_none()
            if challan is None:
                challan = DeliveryChallan(
                    order_id=order.id,
                    warehouse_id=wh.id,
                    challan_number="CHL-SEED-001",
                    challan_date=date.today(),
                    transporter_name="Local Van",
                    vehicle_number="WB39A1234",
                    total_cartons=2,
                    status=ChallanStatus.IN_TRANSIT,
                    created_by=warehouse.id,
                )
                db.add(challan)
                await db.flush()
                cr = (
                    await db.execute(
                        select(ChallanReturn).where(ChallanReturn.return_number == "CHR-SEED-001")
                    )
                ).scalar_one_or_none()
                if cr is None:
                    db.add(
                        ChallanReturn(
                            challan_id=challan.id,
                            return_number="CHR-SEED-001",
                            return_date=date.today(),
                            reason="Damaged outer carton on delivery",
                            disposition_status=ReturnDispositionStatus.QUARANTINED,
                            processed_by=warehouse.id,
                        )
                    )

        if inv:
            iret = (
                await db.execute(
                    select(InvoiceReturn).where(InvoiceReturn.return_number == "IRN-SEED-001")
                )
            ).scalar_one_or_none()
            if iret is None:
                iret = InvoiceReturn(
                    invoice_id=inv.id,
                    return_number="IRN-SEED-001",
                    return_date=date.today(),
                    reason="Near-expiry return from chemist",
                    restock_status=ReturnDispositionStatus.QUARANTINED,
                    refund_subtotal=Decimal("200.00"),
                    refund_sgst=Decimal("12.00"),
                    refund_cgst=Decimal("12.00"),
                    refund_igst=Decimal("0.00"),
                    grand_refund=Decimal("224.00"),
                    created_by=warehouse.id,
                )
                db.add(iret)
                await db.flush()
                cn = (
                    await db.execute(
                        select(CreditNote).where(CreditNote.credit_note_number == "CN-SEED-001")
                    )
                ).scalar_one_or_none()
                if cn is None:
                    db.add(
                        CreditNote(
                            credit_note_number="CN-SEED-001",
                            invoice_id=inv.id,
                            invoice_return_id=iret.id,
                            shopkeeper_id=chemist_user.id,
                            shopkeeper_profile_id=profile.id,
                            issue_date=date.today(),
                            subtotal=Decimal("200.00"),
                            sgst_amount=Decimal("12.00"),
                            cgst_amount=Decimal("12.00"),
                            grand_total=Decimal("224.00"),
                            reason="Credit against IRN-SEED-001",
                            posted_by=warehouse.id,
                        )
                    )

            adv = (
                await db.execute(
                    select(AdvancePayment).where(AdvancePayment.receipt_number == "ADV-SEED-001")
                )
            ).scalar_one_or_none()
            if adv is None:
                db.add(
                    AdvancePayment(
                        receipt_number="ADV-SEED-001",
                        shopkeeper_id=chemist_user.id,
                        shopkeeper_profile_id=profile.id,
                        amount=Decimal("5000.00"),
                        unapplied_amount=Decimal("5000.00"),
                        payment_method=PaymentMethod.BANK_TRANSFER,
                        reference_no="NEFT-SEED-4411",
                        notes="Advance for upcoming orders",
                        recorded_by=warehouse.id,
                    )
                )

        # --- Delivery Boy wave: ASSIGNED + DELIVERED(+POD) + FAILED + cash/UPI collections ---
        packed = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-004"))
        ).scalar_one_or_none()
        if packed is None:
            packed = (
                await db.execute(select(Order).where(Order.order_number == "ORD-SEED-001"))
            ).scalar_one_or_none()

        assigned = (
            await db.execute(
                select(DeliveryAssignment).where(
                    DeliveryAssignment.delivery_boy_id == delivery.id,
                    DeliveryAssignment.status == DeliveryStatus.ASSIGNED,
                )
            )
        ).scalar_one_or_none()
        if assigned is None and packed is not None:
            now = datetime.now(UTC)
            db.add(
                DeliveryAssignment(
                    order_id=packed.id,
                    delivery_boy_id=delivery.id,
                    assigned_by=warehouse.id,
                    run_sequence=2,
                    status=DeliveryStatus.ASSIGNED,
                    delivery_notes="Seed ASSIGNED run for pickup verification",
                    assigned_at=now - timedelta(minutes=25),
                )
            )

        delivered_asn = (
            await db.execute(
                select(DeliveryAssignment).where(
                    DeliveryAssignment.delivery_boy_id == delivery.id,
                    DeliveryAssignment.status == DeliveryStatus.DELIVERED,
                )
            )
        ).scalar_one_or_none()
        hist_order = (
            await db.execute(select(Order).where(Order.order_number == "ORD-SEED-001"))
        ).scalar_one_or_none()
        if delivered_asn is None and hist_order is not None:
            now = datetime.now(UTC)
            delivered_asn = DeliveryAssignment(
                order_id=hist_order.id,
                delivery_boy_id=delivery.id,
                assigned_by=admin.id,
                run_sequence=9,
                status=DeliveryStatus.DELIVERED,
                delivery_notes="Historical delivered run for DB-20",
                assigned_at=now - timedelta(hours=50),
                picked_up_at=now - timedelta(hours=48),
                in_transit_at=now - timedelta(hours=46),
                delivered_at=now - timedelta(hours=44),
            )
            db.add(delivered_asn)
            await db.flush()
            pod_doc = (
                await db.execute(
                    select(DocumentMetadata).where(
                        DocumentMetadata.object_key == "pod/seed/signature-001.png"
                    )
                )
            ).scalar_one_or_none()
            if pod_doc is None:
                pod_doc = DocumentMetadata(
                    owner_type="delivery_assignment",
                    owner_id=delivered_asn.id,
                    storage_bucket="local-pod",
                    object_key="pod/seed/signature-001.png",
                    original_filename="signature-001.png",
                    mime_type="image/png",
                    byte_size=128,
                    scan_status="CLEAN",
                    uploaded_by_user_id=delivery.id,
                )
                db.add(pod_doc)
                await db.flush()
            pod = (
                await db.execute(
                    select(ProofOfDelivery).where(
                        ProofOfDelivery.delivery_assignment_id == delivered_asn.id
                    )
                )
            ).scalar_one_or_none()
            if pod is None:
                db.add(
                    ProofOfDelivery(
                        delivery_assignment_id=delivered_asn.id,
                        order_id=hist_order.id,
                        evidence_type=PodEvidenceType.DIGITAL_SIGNATURE,
                        document_id=pod_doc.id,
                        recipient_name="Ma Tara Owner",
                        recipient_phone="+919900000005",
                        otp_verified=False,
                        is_validated=True,
                        validated_by=delivery.id,
                        validated_at=now - timedelta(hours=44),
                        captured_by=delivery.id,
                        captured_at=now - timedelta(hours=44),
                    )
                )

        failed_asn = (
            await db.execute(
                select(DeliveryAssignment).where(
                    DeliveryAssignment.delivery_boy_id == delivery.id,
                    DeliveryAssignment.status == DeliveryStatus.FAILED,
                )
            )
        ).scalar_one_or_none()
        if failed_asn is None and hist_order is not None:
            now = datetime.now(UTC)
            db.add(
                DeliveryAssignment(
                    order_id=hist_order.id,
                    delivery_boy_id=delivery.id,
                    assigned_by=admin.id,
                    run_sequence=8,
                    status=DeliveryStatus.FAILED,
                    failure_reason="Shop closed on first attempt",
                    disposition_action="REATTEMPT_SCHEDULED",
                    assigned_at=now - timedelta(hours=72),
                    picked_up_at=now - timedelta(hours=70),
                    failed_at=now - timedelta(hours=68),
                )
            )

        cash_pay = (
            await db.execute(select(Payment).where(Payment.payment_number == "PAY-SEED-CASH-01"))
        ).scalar_one_or_none()
        if cash_pay is None:
            now = datetime.now(UTC)
            db.add(
                Payment(
                    payment_number="PAY-SEED-CASH-01",
                    shopkeeper_id=chemist_user.id,
                    shopkeeper_profile_id=profile.id,
                    amount=Decimal("1500.00"),
                    payment_method=PaymentMethod.CASH,
                    status=PaymentStatus.RECORDED,
                    reference_no="CASH-RUN-01",
                    notes="Delivery cash collection seed",
                    recorded_by=delivery.id,
                    paid_at=now - timedelta(hours=3),
                )
            )
            db.add(
                Payment(
                    payment_number="PAY-SEED-UPI-01",
                    shopkeeper_id=chemist_user.id,
                    shopkeeper_profile_id=profile.id,
                    amount=Decimal("800.00"),
                    payment_method=PaymentMethod.UPI,
                    status=PaymentStatus.VERIFIED,
                    reference_no="UPI-DEL-7788",
                    notes="Delivery UPI collection seed",
                    recorded_by=delivery.id,
                    paid_at=now - timedelta(hours=2),
                )
            )

        await db.commit()
        print("Seed complete.")
        print(f"Password for all seeded users: {PASSWORD}")
        print(
            "Users:",
            sa.email,
            admin.email,
            warehouse.email,
            delivery.email,
            chemist_user.email,
            pending_user.email,
        )
        print("Pending chemist OTP (phone +919900000006): 482913")
        print("Super Admin seed: WH-ASN-01, tax configs, PO-SEED-001, ORD-SEED-001/002, INV-SEED-001, PAY-SEED-001")
        print(
            "Warehouse seed: categories/manufacturers, GRN-SEED-001, ORD-SEED-003/004, "
            "CHL-SEED-001, CHR-SEED-001, IRN-SEED-001, CN-SEED-001, ADV-SEED-001, stock movements"
        )
        print(
            "Delivery seed: ASSIGNED run, DELIVERED+POD, FAILED, PAY-SEED-CASH-01, PAY-SEED-UPI-01"
        )

        # --- Retail Shopkeeper wave: schemes + ledger statement rows ---
        retail_touched = False
        products = list((await db.execute(select(Product).limit(3))).scalars().all())
        profile = (
            await db.execute(
                select(ShopkeeperProfile).where(ShopkeeperProfile.user_id == chemist_user.id)
            )
        ).scalar_one()
        if products:
            existing_scheme_codes = set(
                (
                    await db.execute(
                        select(Scheme.code).where(
                            Scheme.code.in_(("SCH-SEED-10P1", "SCH-SEED-PCT5"))
                        )
                    )
                )
                .scalars()
                .all()
            )
            if "SCH-SEED-10P1" not in existing_scheme_codes:
                db.add(
                    Scheme(
                        code="SCH-SEED-10P1",
                        name="Buy 10 Get 1 Free — Dolo",
                        product_id=products[min(1, len(products) - 1)].id,
                        shopkeeper_id=None,
                        scheme_type=SchemeType.BONUS_QTY,
                        min_qty=10,
                        free_qty=1,
                        extra_discount_pct=Decimal("0.00"),
                        is_stackable=False,
                        valid_from=date.today() - timedelta(days=7),
                        valid_to=date.today() + timedelta(days=60),
                        is_active=True,
                        approved_by=admin.id,
                    )
                )
                retail_touched = True
            if "SCH-SEED-PCT5" not in existing_scheme_codes:
                db.add(
                    Scheme(
                        code="SCH-SEED-PCT5",
                        name="5% Extra on Antibiotics",
                        product_id=products[0].id,
                        shopkeeper_id=profile.id,
                        scheme_type=SchemeType.PERCENT_DISCOUNT,
                        min_qty=5,
                        free_qty=0,
                        extra_discount_pct=Decimal("5.00"),
                        is_stackable=False,
                        valid_from=date.today() - timedelta(days=3),
                        valid_to=date.today() + timedelta(days=45),
                        is_active=True,
                        approved_by=admin.id,
                    )
                )
                retail_touched = True
            if retail_touched:
                await db.flush()

        ledger = (
            await db.execute(
                select(CustomerLedgerEntry).where(
                    CustomerLedgerEntry.idempotency_key == "LEDGER-SEED-INV-001"
                )
            )
        ).scalar_one_or_none()
        if ledger is None:
            now = datetime.now(UTC)
            inv = (
                await db.execute(select(Invoice).where(Invoice.invoice_number == "INV-SEED-001"))
            ).scalar_one_or_none()
            pay = (
                await db.execute(select(Payment).where(Payment.payment_number == "PAY-SEED-001"))
            ).scalar_one_or_none()
            if inv is not None:
                db.add(
                    CustomerLedgerEntry(
                        shopkeeper_id=chemist_user.id,
                        shopkeeper_profile_id=profile.id,
                        entry_type=LedgerDirection.DEBIT,
                        amount=inv.grand_total,
                        running_balance=inv.grand_total,
                        source_type="INVOICE",
                        source_id=inv.id,
                        description="Seed invoice INV-SEED-001",
                        idempotency_key="LEDGER-SEED-INV-001",
                        posted_by=admin.id,
                        posted_at=now - timedelta(hours=3),
                    )
                )
                retail_touched = True
            if pay is not None:
                db.add(
                    CustomerLedgerEntry(
                        shopkeeper_id=chemist_user.id,
                        shopkeeper_profile_id=profile.id,
                        entry_type=LedgerDirection.CREDIT,
                        amount=pay.amount,
                        running_balance=(inv.grand_total - pay.amount) if inv else pay.amount,
                        source_type="PAYMENT",
                        source_id=pay.id,
                        description="Seed payment PAY-SEED-001",
                        idempotency_key="LEDGER-SEED-PAY-001",
                        posted_by=delivery.id,
                        posted_at=now - timedelta(hours=1),
                    )
                )
                retail_touched = True
        if retail_touched:
            await db.commit()
            print("Retail seed: SCH-SEED-10P1, SCH-SEED-PCT5, ledger INV/PAY entries")
        else:
            print("Retail seed: schemes/ledger already present")


if __name__ == "__main__":
    asyncio.run(main())
