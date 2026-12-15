"""Complete V1 schema for identity, procurement, warehouse, fulfilment, finance and governance."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0002_complete_v1_schema"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

actor_type_enum = postgresql.ENUM(
    "INTERNAL_USER", "SUPPLIER_USER", "SYSTEM", name="actor_type", create_type=False
)
supplier_status_enum = postgresql.ENUM(
    "PENDING", "APPROVED", "REJECTED", "SUSPENDED", name="supplier_status", create_type=False
)
offer_review_status_enum = postgresql.ENUM(
    "SUBMITTED",
    "UNDER_REVIEW",
    "APPROVED",
    "REJECTED",
    "EXPIRED",
    name="offer_review_status",
    create_type=False,
)
purchase_order_status_enum = postgresql.ENUM(
    "DRAFT",
    "SUBMITTED",
    "APPROVED",
    "SENT_TO_SUPPLIER",
    "ACKNOWLEDGED",
    "PARTIALLY_RECEIVED",
    "RECEIVED",
    "CLOSED",
    "CANCELLED",
    name="purchase_order_status",
    create_type=False,
)
goods_receipt_status_enum = postgresql.ENUM(
    "DRAFT",
    "INSPECTING",
    "PARTIALLY_ACCEPTED",
    "POSTED",
    "REJECTED",
    name="goods_receipt_status",
    create_type=False,
)
inspection_status_enum = postgresql.ENUM(
    "PENDING", "ACCEPTED", "REJECTED", "QUARANTINED", name="inspection_status", create_type=False
)
batch_quality_status_enum = postgresql.ENUM(
    "PENDING_INSPECTION",
    "ACCEPTED",
    "QUARANTINED",
    "DAMAGED",
    "RECALLED",
    "EXPIRED",
    name="batch_quality_status",
    create_type=False,
)
order_status_existing_enum = postgresql.ENUM(
    "DRAFT",
    "PLACED",
    "CONFIRMED",
    "PICKING",
    "PACKED",
    "DISPATCHED",
    "DELIVERED",
    "CANCELLED",
    name="order_status",
    create_type=False,
)
allocation_status_enum = postgresql.ENUM(
    "RESERVED", "PICKED", "DISPATCHED", "RELEASED", name="allocation_status", create_type=False
)
challan_status_enum = postgresql.ENUM(
    "ISSUED",
    "IN_TRANSIT",
    "DELIVERED",
    "PARTIALLY_RETURNED",
    "RETURNED",
    "CANCELLED",
    name="challan_status",
    create_type=False,
)
delivery_status_enum = postgresql.ENUM(
    "ASSIGNED",
    "PICKED_UP",
    "IN_TRANSIT",
    "DELIVERED",
    "FAILED",
    name="delivery_status",
    create_type=False,
)
pod_evidence_type_enum = postgresql.ENUM(
    "DIGITAL_SIGNATURE",
    "COUNTER_STAMP_PHOTO",
    "OTP_VERIFICATION",
    "RECIPIENT_PHOTO",
    name="pod_evidence_type",
    create_type=False,
)
invoice_status_enum = postgresql.ENUM(
    "POSTED",
    "PARTIALLY_PAID",
    "PAID",
    "CREDITED",
    "VOID_REVERSED",
    name="invoice_status",
    create_type=False,
)
return_disposition_status_enum = postgresql.ENUM(
    "QUARANTINED",
    "RESTOCKED",
    "SCRAPPED",
    "SUPPLIER_RETURNED",
    name="return_disposition_status",
    create_type=False,
)
payment_method_enum = postgresql.ENUM(
    "CASH", "UPI", "CHEQUE", "BANK_TRANSFER", name="payment_method", create_type=False
)
payment_status_enum = postgresql.ENUM(
    "RECORDED", "VERIFIED", "REVERSED", "BOUNCED", name="payment_status", create_type=False
)
ledger_direction_enum = postgresql.ENUM(
    "DEBIT", "CREDIT", name="ledger_direction", create_type=False
)
scheme_type_enum = postgresql.ENUM(
    "BONUS_QTY", "PERCENT_DISCOUNT", "COMBINED", name="scheme_type", create_type=False
)
outbox_status_enum = postgresql.ENUM(
    "QUEUED", "SENT", "DELIVERED", "FAILED", "SUPPRESSED", name="outbox_status", create_type=False
)
storage_zone_type_enum = postgresql.ENUM(
    "AMBIENT",
    "COLD_CHAIN",
    "QUARANTINE",
    "NARCOTIC",
    "DISPATCH_BAY",
    name="storage_zone_type",
    create_type=False,
)
idempotency_status_enum = postgresql.ENUM(
    "PROCESSING", "COMPLETED", "FAILED", name="idempotency_status", create_type=False
)

NEW_ENUMS = [
    actor_type_enum,
    supplier_status_enum,
    offer_review_status_enum,
    purchase_order_status_enum,
    goods_receipt_status_enum,
    inspection_status_enum,
    batch_quality_status_enum,
    allocation_status_enum,
    challan_status_enum,
    delivery_status_enum,
    pod_evidence_type_enum,
    invoice_status_enum,
    return_disposition_status_enum,
    payment_method_enum,
    payment_status_enum,
    ledger_direction_enum,
    scheme_type_enum,
    outbox_status_enum,
    storage_zone_type_enum,
    idempotency_status_enum,
]


def upgrade():
    bind = op.get_bind()
    for enum_type in NEW_ENUMS:
        enum_type.create(bind, checkfirst=True)

    # --- Group A: Master reference & governance tables ---
    op.create_table(
        "warehouses",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=30), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("legal_entity_name", sa.String(length=255), nullable=True),
        sa.Column("gstin", sa.String(length=15), nullable=True),
        sa.Column("drug_license_no", sa.String(length=100), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("city", sa.String(length=100), nullable=True),
        sa.Column("state", sa.String(length=100), nullable=True),
        sa.Column("state_code", sa.String(length=2), nullable=True),
        sa.Column("pincode", sa.String(length=10), nullable=True),
        sa.Column("is_default", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "manufacturers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("short_code", sa.String(length=30), nullable=True),
        sa.Column("country", sa.String(length=100), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_manufacturers_name", "manufacturers", ["name"], unique=True)

    op.create_table(
        "categories",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=120), nullable=False),
        sa.Column("parent_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("display_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["parent_id"], ["categories.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_categories_name", "categories", ["name"], unique=True)

    op.create_table(
        "suppliers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=40), nullable=False),
        sa.Column("business_name", sa.String(length=255), nullable=False),
        sa.Column("legal_name", sa.String(length=255), nullable=True),
        sa.Column("contact_name", sa.String(length=255), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("city", sa.String(length=100), nullable=True),
        sa.Column("state", sa.String(length=100), nullable=True),
        sa.Column("state_code", sa.String(length=2), nullable=True),
        sa.Column("pincode", sa.String(length=10), nullable=True),
        sa.Column("gstin", sa.String(length=15), nullable=True),
        sa.Column("pan", sa.String(length=10), nullable=True),
        sa.Column("drug_license_no", sa.String(length=50), nullable=True),
        sa.Column("drug_license_expiry", sa.Date(), nullable=True),
        sa.Column("payment_terms_days", sa.Integer(), nullable=True),
        sa.Column("verification_status", supplier_status_enum, nullable=False),
        sa.Column("verified_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["verified_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_suppliers_business_name", "suppliers", ["business_name"], unique=False)
    op.create_index("ix_suppliers_gstin", "suppliers", ["gstin"], unique=False)
    op.create_index(
        "ix_suppliers_verification_status", "suppliers", ["verification_status"], unique=False
    )

    op.create_table(
        "system_config",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("config_key", sa.String(length=100), nullable=False),
        sa.Column("config_value", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_sensitive", sa.Boolean(), nullable=False),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["updated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("config_key"),
    )

    op.create_table(
        "tax_configurations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=100), nullable=False),
        sa.Column("hsn_code", sa.String(length=20), nullable=True),
        sa.Column("cgst_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("sgst_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("igst_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("cess_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_to", sa.Date(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("cgst_rate >= 0 AND cgst_rate <= 100", name="ck_tax_cgst_range"),
        sa.CheckConstraint("sgst_rate >= 0 AND sgst_rate <= 100", name="ck_tax_sgst_range"),
        sa.CheckConstraint("igst_rate >= 0 AND igst_rate <= 100", name="ck_tax_igst_range"),
        sa.CheckConstraint("cess_rate >= 0 AND cess_rate <= 100", name="ck_tax_cess_range"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_tax_configurations_hsn_code", "tax_configurations", ["hsn_code"])

    op.create_table(
        "audit_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("actor_type", actor_type_enum, nullable=False),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("actor_role", sa.String(length=40), nullable=True),
        sa.Column("action", sa.String(length=100), nullable=False),
        sa.Column("entity_type", sa.String(length=80), nullable=False),
        sa.Column("entity_id", sa.String(length=128), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("before_state", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("after_state", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("request_id", sa.String(length=64), nullable=True),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("user_agent", sa.String(length=512), nullable=True),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_audit_events_action", "audit_events", ["action"])
    op.create_index("ix_audit_events_actor", "audit_events", ["actor_type", "actor_id"])
    op.create_index("ix_audit_events_entity", "audit_events", ["entity_type", "entity_id"])
    op.create_index("ix_audit_events_occurred_at", "audit_events", ["occurred_at"])

    op.create_table(
        "idempotency_keys",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("key", sa.String(length=128), nullable=False),
        sa.Column("actor_type", actor_type_enum, nullable=False),
        sa.Column("actor_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("operation", sa.String(length=100), nullable=False),
        sa.Column("request_hash", sa.String(length=128), nullable=False),
        sa.Column("status", idempotency_status_enum, nullable=False),
        sa.Column("resource_type", sa.String(length=60), nullable=True),
        sa.Column("resource_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("response_payload", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("actor_id", "operation", "key", name="uq_idempotency_actor_op_key"),
    )

    # --- Group B: Warehouse locations & external supplier users ---
    op.create_table(
        "storage_locations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=50), nullable=False),
        sa.Column("zone_type", storage_zone_type_enum, nullable=False),
        sa.Column("description", sa.String(length=255), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("warehouse_id", "code", name="uq_warehouse_location_code"),
    )
    op.create_index("ix_storage_locations_warehouse_id", "storage_locations", ["warehouse_id"])

    op.create_table(
        "supplier_users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("supplier_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("is_primary", sa.Boolean(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("failed_login_attempts", sa.Integer(), nullable=False),
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("password_changed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "email IS NOT NULL OR phone IS NOT NULL", name="ck_supplier_users_email_or_phone"
        ),
        sa.CheckConstraint("failed_login_attempts >= 0", name="ck_supplier_users_failed_logins"),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index("ix_supplier_users_email", "supplier_users", ["email"], unique=True)
    op.create_index("ix_supplier_users_phone", "supplier_users", ["phone"], unique=True)
    op.create_index("ix_supplier_users_supplier_id", "supplier_users", ["supplier_id"])

    # --- Group C: Sessions, tokens, documents, notifications ---
    op.create_table(
        "user_sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("supplier_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("actor_type", actor_type_enum, nullable=False),
        sa.Column("access_jti", sa.String(length=64), nullable=False),
        sa.Column("ip_address", sa.String(length=64), nullable=True),
        sa.Column("user_agent", sa.String(length=512), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_reason", sa.String(length=255), nullable=True),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "user_id IS NOT NULL OR supplier_user_id IS NOT NULL",
            name="ck_user_sessions_actor_present",
        ),
        sa.ForeignKeyConstraint(["supplier_user_id"], ["supplier_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_user_sessions_access_jti", "user_sessions", ["access_jti"], unique=True)
    op.create_index("ix_user_sessions_revoked_at", "user_sessions", ["revoked_at"])
    op.create_index("ix_user_sessions_supplier_user_id", "user_sessions", ["supplier_user_id"])
    op.create_index("ix_user_sessions_user_id", "user_sessions", ["user_id"])

    op.create_table(
        "refresh_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("supplier_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("token_family_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("parent_token_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("replaced_by_token_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "user_id IS NOT NULL OR supplier_user_id IS NOT NULL",
            name="ck_refresh_tokens_actor_present",
        ),
        sa.ForeignKeyConstraint(["parent_token_id"], ["refresh_tokens.id"]),
        sa.ForeignKeyConstraint(["replaced_by_token_id"], ["refresh_tokens.id"]),
        sa.ForeignKeyConstraint(["session_id"], ["user_sessions.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["supplier_user_id"], ["supplier_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index("ix_refresh_tokens_revoked_at", "refresh_tokens", ["revoked_at"])
    op.create_index("ix_refresh_tokens_session_id", "refresh_tokens", ["session_id"])
    op.create_index("ix_refresh_tokens_supplier_user_id", "refresh_tokens", ["supplier_user_id"])
    op.create_index("ix_refresh_tokens_token_family_id", "refresh_tokens", ["token_family_id"])
    op.create_index("ix_refresh_tokens_user_id", "refresh_tokens", ["user_id"])

    op.create_table(
        "password_reset_tokens",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("supplier_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("token_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("used_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("requested_ip", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "user_id IS NOT NULL OR supplier_user_id IS NOT NULL",
            name="ck_password_reset_actor_present",
        ),
        sa.ForeignKeyConstraint(["supplier_user_id"], ["supplier_users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("token_hash"),
    )
    op.create_index(
        "ix_password_reset_tokens_supplier_user_id", "password_reset_tokens", ["supplier_user_id"]
    )
    op.create_index("ix_password_reset_tokens_user_id", "password_reset_tokens", ["user_id"])

    op.create_table(
        "document_metadata",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("owner_type", sa.String(length=50), nullable=False),
        sa.Column("owner_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("storage_bucket", sa.String(length=100), nullable=False),
        sa.Column("object_key", sa.String(length=500), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("mime_type", sa.String(length=100), nullable=False),
        sa.Column("byte_size", sa.Integer(), nullable=False),
        sa.Column("sha256_checksum", sa.String(length=64), nullable=True),
        sa.Column("scan_status", sa.String(length=30), nullable=False),
        sa.Column("uploaded_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("uploaded_by_supplier_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("byte_size >= 0", name="ck_document_byte_size_nonneg"),
        sa.ForeignKeyConstraint(["uploaded_by_supplier_user_id"], ["supplier_users.id"]),
        sa.ForeignKeyConstraint(["uploaded_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("object_key"),
    )
    op.create_index("ix_document_metadata_owner", "document_metadata", ["owner_type", "owner_id"])

    op.create_table(
        "notifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("recipient_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("recipient_supplier_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("category", sa.String(length=50), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("body", sa.Text(), nullable=False),
        sa.Column("channel", sa.String(length=30), nullable=False),
        sa.Column("reference_type", sa.String(length=50), nullable=True),
        sa.Column("reference_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("read_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "recipient_user_id IS NOT NULL OR recipient_supplier_user_id IS NOT NULL",
            name="ck_notifications_recipient_present",
        ),
        sa.ForeignKeyConstraint(
            ["recipient_supplier_user_id"], ["supplier_users.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["recipient_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_notifications_recipient_supplier_user_id",
        "notifications",
        ["recipient_supplier_user_id"],
    )
    op.create_index("ix_notifications_recipient_user_id", "notifications", ["recipient_user_id"])

    op.create_table(
        "notification_outbox",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_type", sa.String(length=80), nullable=False),
        sa.Column("aggregate_type", sa.String(length=50), nullable=False),
        sa.Column("aggregate_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("recipient_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("recipient_supplier_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("channel", sa.String(length=30), nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", outbox_status_enum, nullable=False),
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column("retry_count", sa.Integer(), nullable=False),
        sa.Column("next_retry_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_error", sa.Text(), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("retry_count >= 0", name="ck_outbox_retry_nonneg"),
        sa.ForeignKeyConstraint(["recipient_supplier_user_id"], ["supplier_users.id"]),
        sa.ForeignKeyConstraint(["recipient_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index(
        "ix_notification_outbox_status_retry", "notification_outbox", ["status", "next_retry_at"]
    )

    # --- Group D: Pricing & procurement ---
    op.create_table(
        "supplier_offers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("supplier_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("supplier_sku_code", sa.String(length=60), nullable=True),
        sa.Column("pack_size", sa.String(length=50), nullable=False),
        sa.Column("quoted_rate", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("mrp", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("discount_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("min_order_qty", sa.Integer(), nullable=False),
        sa.Column("declared_available_qty", sa.Integer(), nullable=True),
        sa.Column("lead_time_days", sa.Integer(), nullable=True),
        sa.Column("valid_from", sa.Date(), nullable=False),
        sa.Column("valid_until", sa.Date(), nullable=False),
        sa.Column("source_document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("review_status", offer_review_status_enum, nullable=False),
        sa.Column("reviewed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("review_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("quoted_rate >= 0", name="ck_supplier_offer_rate_nonneg"),
        sa.CheckConstraint("min_order_qty > 0", name="ck_supplier_offer_min_qty_pos"),
        sa.CheckConstraint(
            "discount_pct >= 0 AND discount_pct <= 100", name="ck_supplier_offer_dis_range"
        ),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["reviewed_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["source_document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_supplier_offers_product_id", "supplier_offers", ["product_id"])
    op.create_index("ix_supplier_offers_review_status", "supplier_offers", ["review_status"])
    op.create_index("ix_supplier_offers_supplier_id", "supplier_offers", ["supplier_id"])

    op.create_table(
        "price_lists",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=60), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("customer_tier", sa.String(length=50), nullable=True),
        sa.Column("min_qty", sa.Integer(), nullable=False),
        sa.Column("trade_rate", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("discount1_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("discount2_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("is_tax_inclusive", sa.Boolean(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("effective_from", sa.Date(), nullable=False),
        sa.Column("effective_to", sa.Date(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("min_qty > 0", name="ck_price_lists_min_qty_pos"),
        sa.CheckConstraint("trade_rate >= 0", name="ck_price_lists_rate_nonneg"),
        sa.CheckConstraint(
            "discount1_pct >= 0 AND discount1_pct <= 100", name="ck_price_lists_dis1_range"
        ),
        sa.CheckConstraint(
            "discount2_pct >= 0 AND discount2_pct <= 100", name="ck_price_lists_dis2_range"
        ),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["shopkeeper_profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_price_lists_customer_tier", "price_lists", ["customer_tier"])
    op.create_index("ix_price_lists_product_id", "price_lists", ["product_id"])
    op.create_index("ix_price_lists_shopkeeper_id", "price_lists", ["shopkeeper_id"])

    op.create_table(
        "schemes",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("code", sa.String(length=60), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("scheme_type", scheme_type_enum, nullable=False),
        sa.Column("min_qty", sa.Integer(), nullable=False),
        sa.Column("free_qty", sa.Integer(), nullable=False),
        sa.Column("extra_discount_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("is_stackable", sa.Boolean(), nullable=False),
        sa.Column("valid_from", sa.Date(), nullable=False),
        sa.Column("valid_to", sa.Date(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("min_qty > 0", name="ck_schemes_min_qty_pos"),
        sa.CheckConstraint("free_qty >= 0", name="ck_schemes_free_qty_nonneg"),
        sa.CheckConstraint(
            "extra_discount_pct >= 0 AND extra_discount_pct <= 100",
            name="ck_schemes_extra_dis_range",
        ),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["shopkeeper_profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )
    op.create_index("ix_schemes_product_id", "schemes", ["product_id"])
    op.create_index("ix_schemes_shopkeeper_id", "schemes", ["shopkeeper_id"])

    op.create_table(
        "purchase_orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("po_number", sa.String(length=40), nullable=False),
        sa.Column("supplier_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", purchase_order_status_enum, nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("subtotal", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("discount_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("tax_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("total_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("expected_delivery_date", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("subtotal >= 0", name="ck_po_subtotal_nonneg"),
        sa.CheckConstraint("total_amount >= 0", name="ck_po_total_nonneg"),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"]),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("po_number"),
    )
    op.create_index("ix_purchase_orders_status", "purchase_orders", ["status"])
    op.create_index("ix_purchase_orders_supplier_id", "purchase_orders", ["supplier_id"])
    op.create_index("ix_purchase_orders_warehouse_id", "purchase_orders", ["warehouse_id"])

    op.create_table(
        "purchase_order_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("purchase_order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("supplier_offer_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("ordered_qty", sa.Integer(), nullable=False),
        sa.Column("free_qty", sa.Integer(), nullable=False),
        sa.Column("received_qty", sa.Integer(), nullable=False),
        sa.Column("unit_cost", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("discount_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("tax_rate_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("line_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("supplier_confirmed_qty", sa.Integer(), nullable=True),
        sa.Column("expected_ship_date", sa.Date(), nullable=True),
        sa.CheckConstraint("ordered_qty > 0", name="ck_po_items_ordered_qty_pos"),
        sa.CheckConstraint("free_qty >= 0", name="ck_po_items_free_qty_nonneg"),
        sa.CheckConstraint("received_qty >= 0", name="ck_po_items_received_qty_nonneg"),
        sa.CheckConstraint("unit_cost >= 0", name="ck_po_items_unit_cost_nonneg"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["supplier_offer_id"], ["supplier_offers.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_purchase_order_items_product_id", "purchase_order_items", ["product_id"])
    op.create_index(
        "ix_purchase_order_items_purchase_order_id",
        "purchase_order_items",
        ["purchase_order_id"],
    )

    op.create_table(
        "purchase_invoices",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("purchase_order_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("supplier_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("supplier_invoice_number", sa.String(length=60), nullable=False),
        sa.Column("invoice_date", sa.Date(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("subtotal", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("discount_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("tax_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("grand_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("recorded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("grand_total >= 0", name="ck_purchase_invoice_total_nonneg"),
        sa.ForeignKeyConstraint(["document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"]),
        sa.ForeignKeyConstraint(["recorded_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "supplier_id", "supplier_invoice_number", name="uq_supplier_purchase_invoice"
        ),
    )
    op.create_index(
        "ix_purchase_invoices_purchase_order_id", "purchase_invoices", ["purchase_order_id"]
    )
    op.create_index("ix_purchase_invoices_supplier_id", "purchase_invoices", ["supplier_id"])

    op.create_table(
        "goods_receipts",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("grn_number", sa.String(length=40), nullable=False),
        sa.Column("purchase_order_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("purchase_invoice_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("supplier_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", goods_receipt_status_enum, nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("inspected_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("posted_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["inspected_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["posted_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["purchase_invoice_id"], ["purchase_invoices.id"]),
        sa.ForeignKeyConstraint(["purchase_order_id"], ["purchase_orders.id"]),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"]),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("grn_number"),
    )
    op.create_index(
        "ix_goods_receipts_purchase_invoice_id", "goods_receipts", ["purchase_invoice_id"]
    )
    op.create_index(
        "ix_goods_receipts_purchase_order_id", "goods_receipts", ["purchase_order_id"]
    )
    op.create_index("ix_goods_receipts_status", "goods_receipts", ["status"])
    op.create_index("ix_goods_receipts_supplier_id", "goods_receipts", ["supplier_id"])
    op.create_index("ix_goods_receipts_warehouse_id", "goods_receipts", ["warehouse_id"])

    op.create_table(
        "goods_receipt_lines",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("goods_receipt_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("purchase_order_item_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("storage_location_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("batch_number", sa.String(length=50), nullable=False),
        sa.Column("expiry_date", sa.Date(), nullable=False),
        sa.Column("received_qty", sa.Integer(), nullable=False),
        sa.Column("accepted_qty", sa.Integer(), nullable=False),
        sa.Column("rejected_qty", sa.Integer(), nullable=False),
        sa.Column("free_qty", sa.Integer(), nullable=False),
        sa.Column("purchase_rate", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("mrp", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("inspection_status", inspection_status_enum, nullable=False),
        sa.Column("rejection_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("received_qty > 0", name="ck_grn_lines_received_pos"),
        sa.CheckConstraint("accepted_qty >= 0", name="ck_grn_lines_accepted_nonneg"),
        sa.CheckConstraint("rejected_qty >= 0", name="ck_grn_lines_rejected_nonneg"),
        sa.CheckConstraint("free_qty >= 0", name="ck_grn_lines_free_nonneg"),
        sa.CheckConstraint(
            "accepted_qty + rejected_qty <= received_qty", name="ck_grn_lines_qty_sum"
        ),
        sa.CheckConstraint("purchase_rate >= 0", name="ck_grn_lines_rate_nonneg"),
        sa.CheckConstraint("mrp >= 0", name="ck_grn_lines_mrp_nonneg"),
        sa.ForeignKeyConstraint(["goods_receipt_id"], ["goods_receipts.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["purchase_order_item_id"], ["purchase_order_items.id"]),
        sa.ForeignKeyConstraint(["storage_location_id"], ["storage_locations.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_goods_receipt_lines_goods_receipt_id", "goods_receipt_lines", ["goods_receipt_id"]
    )
    op.create_index("ix_goods_receipt_lines_product_id", "goods_receipt_lines", ["product_id"])

    # --- Group E: Extensions to 0001_initial tables ---
    op.add_column(
        "users",
        sa.Column(
            "failed_login_attempts", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
    )
    op.add_column("users", sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "users", sa.Column("password_changed_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "users", sa.Column("mfa_enabled", sa.Boolean(), server_default=sa.false(), nullable=False)
    )
    op.add_column("users", sa.Column("mfa_secret_encrypted", sa.String(length=255), nullable=True))
    op.add_column("users", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
    op.create_check_constraint(
        "ck_users_email_or_phone", "users", "email IS NOT NULL OR phone IS NOT NULL"
    )
    op.create_check_constraint(
        "ck_users_failed_logins_nonneg", "users", "failed_login_attempts >= 0"
    )

    op.add_column(
        "shopkeeper_profiles", sa.Column("drug_license_expiry", sa.Date(), nullable=True)
    )
    op.add_column(
        "shopkeeper_profiles", sa.Column("fssai_no", sa.String(length=30), nullable=True)
    )
    op.add_column("shopkeeper_profiles", sa.Column("state", sa.String(length=100), nullable=True))
    op.add_column(
        "shopkeeper_profiles", sa.Column("state_code", sa.String(length=2), nullable=True)
    )
    op.add_column("shopkeeper_profiles", sa.Column("pincode", sa.String(length=10), nullable=True))
    op.add_column(
        "shopkeeper_profiles", sa.Column("customer_tier", sa.String(length=50), nullable=True)
    )
    op.add_column(
        "shopkeeper_profiles",
        sa.Column(
            "credit_override_allowed", sa.Boolean(), server_default=sa.false(), nullable=False
        ),
    )
    op.add_column(
        "shopkeeper_profiles",
        sa.Column("is_serviceable", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "shopkeeper_profiles",
        sa.Column("verified_by", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "shopkeeper_profiles",
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column("shopkeeper_profiles", sa.Column("rejection_reason", sa.Text(), nullable=True))
    op.add_column(
        "shopkeeper_profiles",
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "shopkeeper_profiles",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.add_column(
        "shopkeeper_profiles",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_foreign_key(
        "fk_shopkeeper_profiles_verified_by",
        "shopkeeper_profiles",
        "users",
        ["verified_by"],
        ["id"],
    )
    op.create_index("ix_shopkeeper_profiles_gstin", "shopkeeper_profiles", ["gstin"])
    op.create_check_constraint(
        "ck_shopkeeper_credit_limit_nonneg", "shopkeeper_profiles", "credit_limit >= 0"
    )

    op.add_column(
        "delivery_profiles", sa.Column("driver_license_no", sa.String(length=50), nullable=True)
    )
    op.add_column(
        "delivery_profiles",
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.add_column(
        "delivery_profiles",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )

    op.add_column("products", sa.Column("sku_code", sa.String(length=60), nullable=True))
    op.add_column(
        "products", sa.Column("manufacturer_id", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column(
        "products", sa.Column("category_id", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column(
        "products", sa.Column("tax_configuration_id", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column("products", sa.Column("dosage_form", sa.String(length=80), nullable=True))
    op.add_column("products", sa.Column("unit_of_measure", sa.String(length=30), nullable=True))
    op.add_column(
        "products", sa.Column("default_trade_rate", sa.Numeric(precision=10, scale=2), nullable=True)
    )
    op.add_column(
        "products", sa.Column("igst_rate", sa.Numeric(precision=5, scale=2), nullable=True)
    )
    op.add_column(
        "products", sa.Column("schedule_classification", sa.String(length=50), nullable=True)
    )
    op.add_column(
        "products",
        sa.Column("is_cold_chain", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("is_returnable", sa.Boolean(), server_default=sa.true(), nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("min_order_qty", sa.Integer(), server_default=sa.text("1"), nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("order_multiple", sa.Integer(), server_default=sa.text("1"), nullable=False),
    )
    op.add_column("products", sa.Column("low_stock_threshold", sa.Integer(), nullable=True))
    op.add_column("products", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "products",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_unique_constraint("uq_products_sku_code", "products", ["sku_code"])
    op.create_foreign_key(
        "fk_products_manufacturer_id", "products", "manufacturers", ["manufacturer_id"], ["id"]
    )
    op.create_foreign_key(
        "fk_products_category_id", "products", "categories", ["category_id"], ["id"]
    )
    op.create_foreign_key(
        "fk_products_tax_configuration_id",
        "products",
        "tax_configurations",
        ["tax_configuration_id"],
        ["id"],
    )
    op.create_index("ix_products_category_id", "products", ["category_id"])
    op.create_index("ix_products_manufacturer_id", "products", ["manufacturer_id"])
    op.create_index("ix_products_tax_configuration_id", "products", ["tax_configuration_id"])
    op.create_check_constraint("ck_products_min_order_qty_pos", "products", "min_order_qty > 0")
    op.create_check_constraint(
        "ck_products_order_multiple_pos", "products", "order_multiple > 0"
    )
    op.create_check_constraint(
        "ck_products_mrp_nonneg", "products", "default_mrp IS NULL OR default_mrp >= 0"
    )
    op.create_check_constraint(
        "ck_products_trade_rate_nonneg",
        "products",
        "default_trade_rate IS NULL OR default_trade_rate >= 0",
    )

    op.drop_constraint("uq_product_batch", "stock_batches", type_="unique")
    op.add_column(
        "stock_batches", sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column(
        "stock_batches",
        sa.Column("storage_location_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "stock_batches",
        sa.Column("goods_receipt_line_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "stock_batches",
        sa.Column("quantity_reserved", sa.Integer(), server_default=sa.text("0"), nullable=False),
    )
    op.add_column(
        "stock_batches",
        sa.Column("quantity_damaged", sa.Integer(), server_default=sa.text("0"), nullable=False),
    )
    op.add_column(
        "stock_batches",
        sa.Column(
            "free_quantity_received", sa.Integer(), server_default=sa.text("0"), nullable=False
        ),
    )
    op.add_column(
        "stock_batches",
        sa.Column("is_recalled", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.add_column(
        "stock_batches",
        sa.Column("is_damaged", sa.Boolean(), server_default=sa.false(), nullable=False),
    )
    op.add_column(
        "stock_batches",
        sa.Column(
            "quality_status",
            batch_quality_status_enum,
            server_default=sa.text("'ACCEPTED'"),
            nullable=False,
        ),
    )
    op.add_column(
        "stock_batches",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
    )
    op.create_foreign_key(
        "fk_stock_batches_warehouse_id", "stock_batches", "warehouses", ["warehouse_id"], ["id"]
    )
    op.create_foreign_key(
        "fk_stock_batches_storage_location_id",
        "stock_batches",
        "storage_locations",
        ["storage_location_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_stock_batches_grn_line_id",
        "stock_batches",
        "goods_receipt_lines",
        ["goods_receipt_line_id"],
        ["id"],
    )
    op.create_unique_constraint(
        "uq_warehouse_product_batch_receipt",
        "stock_batches",
        ["warehouse_id", "product_id", "batch_number", "goods_receipt_line_id"],
    )
    op.create_index("ix_stock_batches_warehouse_id", "stock_batches", ["warehouse_id"])
    op.create_index(
        "ix_stock_batches_storage_location_id", "stock_batches", ["storage_location_id"]
    )
    op.create_index(
        "ix_stock_batches_goods_receipt_line_id", "stock_batches", ["goods_receipt_line_id"]
    )
    op.create_index(
        "ix_stock_batch_wh_product_lot",
        "stock_batches",
        ["warehouse_id", "product_id", "batch_number"],
    )
    op.create_check_constraint(
        "ck_stock_reserved_nonnegative", "stock_batches", "quantity_reserved >= 0"
    )
    op.create_check_constraint(
        "ck_stock_sold_nonnegative", "stock_batches", "quantity_sold >= 0"
    )
    op.create_check_constraint(
        "ck_stock_damaged_nonnegative", "stock_batches", "quantity_damaged >= 0"
    )
    op.create_check_constraint(
        "ck_stock_free_nonnegative", "stock_batches", "free_quantity_received >= 0"
    )
    op.create_check_constraint(
        "ck_stock_purchase_rate_nonnegative", "stock_batches", "purchase_rate >= 0"
    )
    op.create_check_constraint("ck_stock_mrp_nonnegative", "stock_batches", "mrp >= 0")

    op.add_column(
        "stock_movements", sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column("stock_movements", sa.Column("before_qty", sa.Integer(), nullable=True))
    op.add_column("stock_movements", sa.Column("after_qty", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_stock_movements_warehouse_id", "stock_movements", "warehouses", ["warehouse_id"], ["id"]
    )
    op.create_index("ix_stock_movements_warehouse_id", "stock_movements", ["warehouse_id"])
    op.create_index(
        "ix_stock_movements_ref", "stock_movements", ["reference_type", "reference_id"]
    )
    op.create_index("ix_stock_movements_created_at", "stock_movements", ["created_at"])

    op.add_column(
        "orders",
        sa.Column("shopkeeper_profile_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.add_column(
        "orders", sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=True)
    )
    op.add_column(
        "orders",
        sa.Column(
            "currency", sa.String(length=3), server_default=sa.text("'INR'"), nullable=False
        ),
    )
    op.add_column("orders", sa.Column("idempotency_key", sa.String(length=128), nullable=True))
    op.add_column(
        "orders", sa.Column("expected_processing_window", sa.String(length=120), nullable=True)
    )
    op.add_column("orders", sa.Column("cancellation_reason", sa.Text(), nullable=True))
    op.add_column("orders", sa.Column("packed_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("orders", sa.Column("dispatched_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("orders", sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("orders", sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True))
    op.create_unique_constraint("uq_orders_idempotency_key", "orders", ["idempotency_key"])
    op.create_foreign_key(
        "fk_orders_shopkeeper_profile_id",
        "orders",
        "shopkeeper_profiles",
        ["shopkeeper_profile_id"],
        ["id"],
    )
    op.create_foreign_key(
        "fk_orders_warehouse_id", "orders", "warehouses", ["warehouse_id"], ["id"]
    )
    op.create_index("ix_orders_shopkeeper_profile_id", "orders", ["shopkeeper_profile_id"])
    op.create_index("ix_orders_warehouse_id", "orders", ["warehouse_id"])
    op.create_index("ix_orders_shopkeeper_status", "orders", ["shopkeeper_id", "status"])
    op.create_index("ix_orders_status_placed", "orders", ["status", "placed_at"])
    op.create_check_constraint("ck_orders_total_nonneg", "orders", "total_amount >= 0")
    op.create_check_constraint("ck_orders_discount_nonneg", "orders", "discount_amount >= 0")
    op.create_check_constraint("ck_orders_gst_nonneg", "orders", "gst_amount >= 0")
    op.create_check_constraint("ck_orders_net_nonneg", "orders", "net_amount >= 0")

    op.add_column(
        "order_items",
        sa.Column("free_quantity", sa.Integer(), server_default=sa.text("0"), nullable=False),
    )
    op.add_column(
        "order_items",
        sa.Column("picked_quantity", sa.Integer(), server_default=sa.text("0"), nullable=False),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "discount2_pct",
            sa.Numeric(precision=5, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "tax_rate_cgst",
            sa.Numeric(precision=5, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "tax_rate_sgst",
            sa.Numeric(precision=5, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "tax_rate_igst",
            sa.Numeric(precision=5, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "taxable_value",
            sa.Numeric(precision=12, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "cgst_amount",
            sa.Numeric(precision=12, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "sgst_amount",
            sa.Numeric(precision=12, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "igst_amount",
            sa.Numeric(precision=12, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_items",
        sa.Column(
            "line_total",
            sa.Numeric(precision=12, scale=2),
            server_default=sa.text("0.00"),
            nullable=False,
        ),
    )
    op.add_column("order_items", sa.Column("short_pick_reason", sa.Text(), nullable=True))
    op.create_check_constraint("ck_order_items_qty_pos", "order_items", "quantity > 0")
    op.create_check_constraint(
        "ck_order_items_free_qty_nonneg", "order_items", "free_quantity >= 0"
    )
    op.create_check_constraint(
        "ck_order_items_unit_rate_nonneg", "order_items", "unit_rate >= 0"
    )
    op.create_check_constraint(
        "ck_order_items_dis1_range", "order_items", "discount_pct >= 0 AND discount_pct <= 100"
    )
    op.create_check_constraint(
        "ck_order_items_dis2_range", "order_items", "discount2_pct >= 0 AND discount2_pct <= 100"
    )

    op.add_column(
        "order_allocations",
        sa.Column(
            "status",
            allocation_status_enum,
            server_default=sa.text("'RESERVED'"),
            nullable=False,
        ),
    )
    op.add_column(
        "order_allocations", sa.Column("released_at", sa.DateTime(timezone=True), nullable=True)
    )
    op.add_column(
        "order_allocations",
        sa.Column("released_by", postgresql.UUID(as_uuid=True), nullable=True),
    )
    op.create_foreign_key(
        "fk_order_allocations_released_by", "order_allocations", "users", ["released_by"], ["id"]
    )
    op.create_check_constraint(
        "ck_order_allocations_qty_positive", "order_allocations", "quantity > 0"
    )

    # --- Group F: Order status history, challans, deliveries & POD ---
    op.create_table(
        "order_status_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("from_status", order_status_existing_enum, nullable=True),
        sa.Column("to_status", order_status_existing_enum, nullable=False),
        sa.Column("changed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("changed_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["changed_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_order_status_history_order_id", "order_status_history", ["order_id"])
    op.create_index(
        "ix_order_status_history_order_time", "order_status_history", ["order_id", "changed_at"]
    )

    op.create_table(
        "delivery_challans",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("challan_number", sa.String(length=30), nullable=False),
        sa.Column("challan_date", sa.Date(), nullable=False),
        sa.Column("transporter_name", sa.String(length=100), nullable=True),
        sa.Column("vehicle_number", sa.String(length=50), nullable=True),
        sa.Column("total_cartons", sa.Integer(), nullable=False),
        sa.Column("eway_bill_number", sa.String(length=50), nullable=True),
        sa.Column("status", challan_status_enum, nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("total_cartons >= 1", name="ck_challan_cartons_pos"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("challan_number"),
    )
    op.create_index("ix_delivery_challans_order_id", "delivery_challans", ["order_id"])
    op.create_index("ix_delivery_challans_status", "delivery_challans", ["status"])
    op.create_index("ix_delivery_challans_warehouse_id", "delivery_challans", ["warehouse_id"])

    op.create_table(
        "challan_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("challan_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_item_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stock_batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("free_quantity", sa.Integer(), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_challan_items_qty_pos"),
        sa.CheckConstraint("free_quantity >= 0", name="ck_challan_items_free_nonneg"),
        sa.ForeignKeyConstraint(["challan_id"], ["delivery_challans.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["order_item_id"], ["order_items.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["stock_batch_id"], ["stock_batches.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_challan_items_challan_id", "challan_items", ["challan_id"])

    op.create_table(
        "challan_returns",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("challan_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("return_number", sa.String(length=30), nullable=False),
        sa.Column("return_date", sa.Date(), nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=False),
        sa.Column("disposition_status", return_disposition_status_enum, nullable=False),
        sa.Column("processed_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("approved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["approved_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["challan_id"], ["delivery_challans.id"]),
        sa.ForeignKeyConstraint(["processed_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("return_number"),
    )
    op.create_index("ix_challan_returns_challan_id", "challan_returns", ["challan_id"])

    op.create_table(
        "challan_return_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("challan_return_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("challan_item_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stock_batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_challan_return_items_qty_pos"),
        sa.ForeignKeyConstraint(["challan_item_id"], ["challan_items.id"]),
        sa.ForeignKeyConstraint(
            ["challan_return_id"], ["challan_returns.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["stock_batch_id"], ["stock_batches.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_challan_return_items_challan_return_id",
        "challan_return_items",
        ["challan_return_id"],
    )

    op.create_table(
        "delivery_assignments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("challan_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("delivery_boy_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("assigned_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("run_sequence", sa.Integer(), nullable=True),
        sa.Column("status", delivery_status_enum, nullable=False),
        sa.Column("delivery_notes", sa.Text(), nullable=True),
        sa.Column("failure_reason", sa.Text(), nullable=True),
        sa.Column("disposition_action", sa.String(length=80), nullable=True),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("picked_up_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("in_transit_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("delivered_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["assigned_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["challan_id"], ["delivery_challans.id"]),
        sa.ForeignKeyConstraint(["delivery_boy_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_delivery_assignments_challan_id", "delivery_assignments", ["challan_id"])
    op.create_index(
        "ix_delivery_assignments_courier_status",
        "delivery_assignments",
        ["delivery_boy_id", "status"],
    )
    op.create_index(
        "ix_delivery_assignments_delivery_boy_id", "delivery_assignments", ["delivery_boy_id"]
    )
    op.create_index("ix_delivery_assignments_order_id", "delivery_assignments", ["order_id"])

    op.create_table(
        "pod_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("delivery_assignment_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("evidence_type", pod_evidence_type_enum, nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("recipient_name", sa.String(length=255), nullable=False),
        sa.Column("recipient_phone", sa.String(length=20), nullable=True),
        sa.Column("otp_verified", sa.Boolean(), nullable=False),
        sa.Column("latitude", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("longitude", sa.Numeric(precision=9, scale=6), nullable=True),
        sa.Column("is_validated", sa.Boolean(), nullable=False),
        sa.Column("validated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("validated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("captured_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("captured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["captured_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["delivery_assignment_id"], ["delivery_assignments.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.ForeignKeyConstraint(["validated_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_pod_records_delivery_assignment_id", "pod_records", ["delivery_assignment_id"])
    op.create_index("ix_pod_records_order_id", "pod_records", ["order_id"])

    # --- Group G: Financial invoices, returns, credit notes, payments, ledgers, ratings ---
    op.create_table(
        "invoices",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_profile_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("warehouse_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("invoice_number", sa.String(length=30), nullable=False),
        sa.Column("invoice_date", sa.Date(), nullable=False),
        sa.Column("status", invoice_status_enum, nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("seller_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("buyer_snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("subtotal", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("total_discount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("taxable_value", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("total_sgst", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("total_cgst", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("total_igst", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("round_off_amount", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("grand_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("irn", sa.String(length=100), nullable=True),
        sa.Column("eway_bill_number", sa.String(length=50), nullable=True),
        sa.Column("pdf_document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("posted_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("subtotal >= 0", name="ck_invoices_subtotal_nonneg"),
        sa.CheckConstraint("total_discount >= 0", name="ck_invoices_discount_nonneg"),
        sa.CheckConstraint("taxable_value >= 0", name="ck_invoices_taxable_nonneg"),
        sa.CheckConstraint("grand_total >= 0", name="ck_invoices_grand_total_nonneg"),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"]),
        sa.ForeignKeyConstraint(["pdf_document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["posted_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_profile_id"], ["shopkeeper_profiles.id"]),
        sa.ForeignKeyConstraint(["warehouse_id"], ["warehouses.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint("invoice_number"),
    )
    op.create_index("ix_invoices_invoice_date", "invoices", ["invoice_date"])
    op.create_index("ix_invoices_order_id", "invoices", ["order_id"])
    op.create_index("ix_invoices_shopkeeper_id", "invoices", ["shopkeeper_id"])
    op.create_index("ix_invoices_shopkeeper_profile_id", "invoices", ["shopkeeper_profile_id"])
    op.create_index("ix_invoices_status", "invoices", ["status"])
    op.create_index("ix_invoices_warehouse_id", "invoices", ["warehouse_id"])

    op.create_table(
        "invoice_lines",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("invoice_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_item_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stock_batch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("product_name_snapshot", sa.String(length=255), nullable=False),
        sa.Column("pack_size_snapshot", sa.String(length=50), nullable=False),
        sa.Column("hsn_code_snapshot", sa.String(length=20), nullable=True),
        sa.Column("batch_number_snapshot", sa.String(length=50), nullable=True),
        sa.Column("expiry_date_snapshot", sa.Date(), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("free_quantity", sa.Integer(), nullable=False),
        sa.Column("mrp", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("unit_rate", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("discount1_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("discount2_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("taxable_value", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("cgst_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("cgst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("sgst_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("sgst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("igst_rate", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.Column("igst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("line_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_invoice_lines_qty_pos"),
        sa.CheckConstraint("free_quantity >= 0", name="ck_invoice_lines_free_nonneg"),
        sa.CheckConstraint("line_total >= 0", name="ck_invoice_lines_total_nonneg"),
        sa.ForeignKeyConstraint(["invoice_id"], ["invoices.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["order_item_id"], ["order_items.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["stock_batch_id"], ["stock_batches.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_invoice_lines_invoice_id", "invoice_lines", ["invoice_id"])

    op.create_table(
        "invoice_returns",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("invoice_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("return_number", sa.String(length=30), nullable=False),
        sa.Column("return_date", sa.Date(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("restock_status", return_disposition_status_enum, nullable=False),
        sa.Column("refund_subtotal", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("refund_sgst", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("refund_cgst", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("refund_igst", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("grand_refund", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("disposition_approved_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("disposition_approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("grand_refund >= 0", name="ck_invoice_returns_refund_nonneg"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["disposition_approved_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["invoice_id"], ["invoices.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("return_number"),
    )
    op.create_index("ix_invoice_returns_invoice_id", "invoice_returns", ["invoice_id"])

    op.create_table(
        "invoice_return_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("invoice_return_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("invoice_line_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stock_batch_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_rate_snapshot", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("taxable_refund", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("sgst_refund", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("cgst_refund", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("igst_refund", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("refund_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.CheckConstraint("quantity > 0", name="ck_invoice_return_items_qty_pos"),
        sa.CheckConstraint("refund_amount >= 0", name="ck_invoice_return_items_refund_nonneg"),
        sa.ForeignKeyConstraint(["invoice_line_id"], ["invoice_lines.id"]),
        sa.ForeignKeyConstraint(
            ["invoice_return_id"], ["invoice_returns.id"], ondelete="CASCADE"
        ),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["stock_batch_id"], ["stock_batches.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_invoice_return_items_invoice_return_id",
        "invoice_return_items",
        ["invoice_return_id"],
    )

    op.create_table(
        "credit_notes",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("credit_note_number", sa.String(length=30), nullable=False),
        sa.Column("invoice_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("invoice_return_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_profile_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("issue_date", sa.Date(), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("subtotal", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("sgst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("cgst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("igst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("round_off_amount", sa.Numeric(precision=6, scale=2), nullable=False),
        sa.Column("grand_total", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("pdf_document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("posted_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("grand_total >= 0", name="ck_credit_notes_total_nonneg"),
        sa.ForeignKeyConstraint(["invoice_id"], ["invoices.id"]),
        sa.ForeignKeyConstraint(["invoice_return_id"], ["invoice_returns.id"]),
        sa.ForeignKeyConstraint(["pdf_document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["posted_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_profile_id"], ["shopkeeper_profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("credit_note_number"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint("invoice_return_id"),
    )
    op.create_index("ix_credit_notes_invoice_id", "credit_notes", ["invoice_id"])
    op.create_index("ix_credit_notes_shopkeeper_id", "credit_notes", ["shopkeeper_id"])
    op.create_index(
        "ix_credit_notes_shopkeeper_profile_id", "credit_notes", ["shopkeeper_profile_id"]
    )

    op.create_table(
        "advance_payments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("receipt_number", sa.String(length=30), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_profile_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("unapplied_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("payment_method", payment_method_enum, nullable=False),
        sa.Column("reference_no", sa.String(length=100), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("evidence_document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("recorded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_advance_payments_amt_pos"),
        sa.CheckConstraint("unapplied_amount >= 0", name="ck_advance_payments_unapplied_nonneg"),
        sa.ForeignKeyConstraint(["evidence_document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["recorded_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_profile_id"], ["shopkeeper_profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint("receipt_number"),
    )
    op.create_index("ix_advance_payments_shopkeeper_id", "advance_payments", ["shopkeeper_id"])
    op.create_index(
        "ix_advance_payments_shopkeeper_profile_id",
        "advance_payments",
        ["shopkeeper_profile_id"],
    )

    op.create_table(
        "payments",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("payment_number", sa.String(length=30), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_profile_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("payment_method", payment_method_enum, nullable=False),
        sa.Column("status", payment_status_enum, nullable=False),
        sa.Column("reference_no", sa.String(length=100), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("evidence_document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("recorded_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_payments_amt_pos"),
        sa.ForeignKeyConstraint(["evidence_document_id"], ["document_metadata.id"]),
        sa.ForeignKeyConstraint(["recorded_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_profile_id"], ["shopkeeper_profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint("payment_number"),
    )
    op.create_index("ix_payments_shopkeeper_id", "payments", ["shopkeeper_id"])
    op.create_index("ix_payments_shopkeeper_profile_id", "payments", ["shopkeeper_profile_id"])

    op.create_table(
        "payment_allocations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("payment_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("advance_payment_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("invoice_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("allocated_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("allocated_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("allocated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "payment_id IS NOT NULL OR advance_payment_id IS NOT NULL",
            name="ck_payment_alloc_source",
        ),
        sa.CheckConstraint("allocated_amount > 0", name="ck_payment_alloc_positive"),
        sa.ForeignKeyConstraint(["advance_payment_id"], ["advance_payments.id"]),
        sa.ForeignKeyConstraint(["allocated_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["invoice_id"], ["invoices.id"]),
        sa.ForeignKeyConstraint(["payment_id"], ["payments.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_payment_allocations_advance_payment_id",
        "payment_allocations",
        ["advance_payment_id"],
    )
    op.create_index("ix_payment_allocations_invoice_id", "payment_allocations", ["invoice_id"])
    op.create_index("ix_payment_allocations_payment_id", "payment_allocations", ["payment_id"])

    op.create_table(
        "customer_ledger_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_profile_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entry_type", ledger_direction_enum, nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("running_balance", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("source_type", sa.String(length=40), nullable=False),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reversal_of_entry_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("posted_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_customer_ledger_amount_pos"),
        sa.ForeignKeyConstraint(["posted_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["reversal_of_entry_id"], ["customer_ledger_entries.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_profile_id"], ["shopkeeper_profiles.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint(
            "source_type", "source_id", "entry_type", name="uq_customer_ledger_source"
        ),
    )
    op.create_index(
        "ix_customer_ledger_entries_shopkeeper_id", "customer_ledger_entries", ["shopkeeper_id"]
    )
    op.create_index(
        "ix_customer_ledger_entries_shopkeeper_profile_id",
        "customer_ledger_entries",
        ["shopkeeper_profile_id"],
    )
    op.create_index(
        "ix_customer_ledger_shopkeeper_time",
        "customer_ledger_entries",
        ["shopkeeper_profile_id", "posted_at"],
    )

    op.create_table(
        "supplier_ledger_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("supplier_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entry_type", ledger_direction_enum, nullable=False),
        sa.Column("amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("running_balance", sa.Numeric(precision=12, scale=2), nullable=True),
        sa.Column("source_type", sa.String(length=40), nullable=False),
        sa.Column("source_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reversal_of_entry_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=True),
        sa.Column("posted_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("amount > 0", name="ck_supplier_ledger_amount_pos"),
        sa.ForeignKeyConstraint(["posted_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["reversal_of_entry_id"], ["supplier_ledger_entries.id"]),
        sa.ForeignKeyConstraint(["supplier_id"], ["suppliers.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
        sa.UniqueConstraint(
            "supplier_id",
            "source_type",
            "source_id",
            "entry_type",
            name="uq_supplier_ledger_source",
        ),
    )
    op.create_index(
        "ix_supplier_ledger_entries_supplier_id", "supplier_ledger_entries", ["supplier_id"]
    )
    op.create_index(
        "ix_supplier_ledger_supplier_time", "supplier_ledger_entries", ["supplier_id", "posted_at"]
    )

    op.create_table(
        "product_ratings",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_item_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("review_text", sa.Text(), nullable=True),
        sa.Column("is_visible", sa.Boolean(), nullable=False),
        sa.Column("moderated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("moderated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("rating >= 1 AND rating <= 5", name="ck_product_ratings_stars_range"),
        sa.ForeignKeyConstraint(["moderated_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["order_item_id"], ["order_items.id"]),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("order_item_id"),
    )
    op.create_index("ix_product_ratings_product_id", "product_ratings", ["product_id"])
    op.create_index("ix_product_ratings_shopkeeper_id", "product_ratings", ["shopkeeper_id"])


def downgrade():
    # --- Reverse Group G ---
    op.drop_index("ix_product_ratings_shopkeeper_id", table_name="product_ratings")
    op.drop_index("ix_product_ratings_product_id", table_name="product_ratings")
    op.drop_table("product_ratings")

    op.drop_index("ix_supplier_ledger_supplier_time", table_name="supplier_ledger_entries")
    op.drop_index("ix_supplier_ledger_entries_supplier_id", table_name="supplier_ledger_entries")
    op.drop_table("supplier_ledger_entries")

    op.drop_index("ix_customer_ledger_shopkeeper_time", table_name="customer_ledger_entries")
    op.drop_index(
        "ix_customer_ledger_entries_shopkeeper_profile_id", table_name="customer_ledger_entries"
    )
    op.drop_index("ix_customer_ledger_entries_shopkeeper_id", table_name="customer_ledger_entries")
    op.drop_table("customer_ledger_entries")

    op.drop_index("ix_payment_allocations_payment_id", table_name="payment_allocations")
    op.drop_index("ix_payment_allocations_invoice_id", table_name="payment_allocations")
    op.drop_index("ix_payment_allocations_advance_payment_id", table_name="payment_allocations")
    op.drop_table("payment_allocations")

    op.drop_index("ix_payments_shopkeeper_profile_id", table_name="payments")
    op.drop_index("ix_payments_shopkeeper_id", table_name="payments")
    op.drop_table("payments")

    op.drop_index("ix_advance_payments_shopkeeper_profile_id", table_name="advance_payments")
    op.drop_index("ix_advance_payments_shopkeeper_id", table_name="advance_payments")
    op.drop_table("advance_payments")

    op.drop_index("ix_credit_notes_shopkeeper_profile_id", table_name="credit_notes")
    op.drop_index("ix_credit_notes_shopkeeper_id", table_name="credit_notes")
    op.drop_index("ix_credit_notes_invoice_id", table_name="credit_notes")
    op.drop_table("credit_notes")

    op.drop_index(
        "ix_invoice_return_items_invoice_return_id", table_name="invoice_return_items"
    )
    op.drop_table("invoice_return_items")

    op.drop_index("ix_invoice_returns_invoice_id", table_name="invoice_returns")
    op.drop_table("invoice_returns")

    op.drop_index("ix_invoice_lines_invoice_id", table_name="invoice_lines")
    op.drop_table("invoice_lines")

    op.drop_index("ix_invoices_warehouse_id", table_name="invoices")
    op.drop_index("ix_invoices_status", table_name="invoices")
    op.drop_index("ix_invoices_shopkeeper_profile_id", table_name="invoices")
    op.drop_index("ix_invoices_shopkeeper_id", table_name="invoices")
    op.drop_index("ix_invoices_order_id", table_name="invoices")
    op.drop_index("ix_invoices_invoice_date", table_name="invoices")
    op.drop_table("invoices")

    # --- Reverse Group F ---
    op.drop_index("ix_pod_records_order_id", table_name="pod_records")
    op.drop_index("ix_pod_records_delivery_assignment_id", table_name="pod_records")
    op.drop_table("pod_records")

    op.drop_index("ix_delivery_assignments_order_id", table_name="delivery_assignments")
    op.drop_index("ix_delivery_assignments_delivery_boy_id", table_name="delivery_assignments")
    op.drop_index("ix_delivery_assignments_courier_status", table_name="delivery_assignments")
    op.drop_index("ix_delivery_assignments_challan_id", table_name="delivery_assignments")
    op.drop_table("delivery_assignments")

    op.drop_index(
        "ix_challan_return_items_challan_return_id", table_name="challan_return_items"
    )
    op.drop_table("challan_return_items")

    op.drop_index("ix_challan_returns_challan_id", table_name="challan_returns")
    op.drop_table("challan_returns")

    op.drop_index("ix_challan_items_challan_id", table_name="challan_items")
    op.drop_table("challan_items")

    op.drop_index("ix_delivery_challans_warehouse_id", table_name="delivery_challans")
    op.drop_index("ix_delivery_challans_status", table_name="delivery_challans")
    op.drop_index("ix_delivery_challans_order_id", table_name="delivery_challans")
    op.drop_table("delivery_challans")

    op.drop_index("ix_order_status_history_order_time", table_name="order_status_history")
    op.drop_index("ix_order_status_history_order_id", table_name="order_status_history")
    op.drop_table("order_status_history")

    # --- Reverse Group E ---
    op.drop_constraint("ck_order_allocations_qty_positive", "order_allocations", type_="check")
    op.drop_constraint("fk_order_allocations_released_by", "order_allocations", type_="foreignkey")
    op.drop_column("order_allocations", "released_by")
    op.drop_column("order_allocations", "released_at")
    op.drop_column("order_allocations", "status")

    op.drop_constraint("ck_order_items_dis2_range", "order_items", type_="check")
    op.drop_constraint("ck_order_items_dis1_range", "order_items", type_="check")
    op.drop_constraint("ck_order_items_unit_rate_nonneg", "order_items", type_="check")
    op.drop_constraint("ck_order_items_free_qty_nonneg", "order_items", type_="check")
    op.drop_constraint("ck_order_items_qty_pos", "order_items", type_="check")
    for col in (
        "short_pick_reason",
        "line_total",
        "igst_amount",
        "sgst_amount",
        "cgst_amount",
        "taxable_value",
        "tax_rate_igst",
        "tax_rate_sgst",
        "tax_rate_cgst",
        "discount2_pct",
        "picked_quantity",
        "free_quantity",
    ):
        op.drop_column("order_items", col)

    op.drop_constraint("ck_orders_net_nonneg", "orders", type_="check")
    op.drop_constraint("ck_orders_gst_nonneg", "orders", type_="check")
    op.drop_constraint("ck_orders_discount_nonneg", "orders", type_="check")
    op.drop_constraint("ck_orders_total_nonneg", "orders", type_="check")
    op.drop_index("ix_orders_status_placed", table_name="orders")
    op.drop_index("ix_orders_shopkeeper_status", table_name="orders")
    op.drop_index("ix_orders_warehouse_id", table_name="orders")
    op.drop_index("ix_orders_shopkeeper_profile_id", table_name="orders")
    op.drop_constraint("fk_orders_warehouse_id", "orders", type_="foreignkey")
    op.drop_constraint("fk_orders_shopkeeper_profile_id", "orders", type_="foreignkey")
    op.drop_constraint("uq_orders_idempotency_key", "orders", type_="unique")
    for col in (
        "cancelled_at",
        "delivered_at",
        "dispatched_at",
        "packed_at",
        "cancellation_reason",
        "expected_processing_window",
        "idempotency_key",
        "currency",
        "warehouse_id",
        "shopkeeper_profile_id",
    ):
        op.drop_column("orders", col)

    op.drop_index("ix_stock_movements_created_at", table_name="stock_movements")
    op.drop_index("ix_stock_movements_ref", table_name="stock_movements")
    op.drop_index("ix_stock_movements_warehouse_id", table_name="stock_movements")
    op.drop_constraint("fk_stock_movements_warehouse_id", "stock_movements", type_="foreignkey")
    op.drop_column("stock_movements", "after_qty")
    op.drop_column("stock_movements", "before_qty")
    op.drop_column("stock_movements", "warehouse_id")

    op.drop_constraint("ck_stock_mrp_nonnegative", "stock_batches", type_="check")
    op.drop_constraint("ck_stock_purchase_rate_nonnegative", "stock_batches", type_="check")
    op.drop_constraint("ck_stock_free_nonnegative", "stock_batches", type_="check")
    op.drop_constraint("ck_stock_damaged_nonnegative", "stock_batches", type_="check")
    op.drop_constraint("ck_stock_sold_nonnegative", "stock_batches", type_="check")
    op.drop_constraint("ck_stock_reserved_nonnegative", "stock_batches", type_="check")
    op.drop_index("ix_stock_batch_wh_product_lot", table_name="stock_batches")
    op.drop_index("ix_stock_batches_goods_receipt_line_id", table_name="stock_batches")
    op.drop_index("ix_stock_batches_storage_location_id", table_name="stock_batches")
    op.drop_index("ix_stock_batches_warehouse_id", table_name="stock_batches")
    op.drop_constraint("uq_warehouse_product_batch_receipt", "stock_batches", type_="unique")
    op.drop_constraint("fk_stock_batches_grn_line_id", "stock_batches", type_="foreignkey")
    op.drop_constraint(
        "fk_stock_batches_storage_location_id", "stock_batches", type_="foreignkey"
    )
    op.drop_constraint("fk_stock_batches_warehouse_id", "stock_batches", type_="foreignkey")
    for col in (
        "updated_at",
        "quality_status",
        "is_damaged",
        "is_recalled",
        "free_quantity_received",
        "quantity_damaged",
        "quantity_reserved",
        "goods_receipt_line_id",
        "storage_location_id",
        "warehouse_id",
    ):
        op.drop_column("stock_batches", col)
    op.create_unique_constraint("uq_product_batch", "stock_batches", ["product_id", "batch_number"])

    op.drop_constraint("ck_products_trade_rate_nonneg", "products", type_="check")
    op.drop_constraint("ck_products_mrp_nonneg", "products", type_="check")
    op.drop_constraint("ck_products_order_multiple_pos", "products", type_="check")
    op.drop_constraint("ck_products_min_order_qty_pos", "products", type_="check")
    op.drop_index("ix_products_tax_configuration_id", table_name="products")
    op.drop_index("ix_products_manufacturer_id", table_name="products")
    op.drop_index("ix_products_category_id", table_name="products")
    op.drop_constraint("fk_products_tax_configuration_id", "products", type_="foreignkey")
    op.drop_constraint("fk_products_category_id", "products", type_="foreignkey")
    op.drop_constraint("fk_products_manufacturer_id", "products", type_="foreignkey")
    op.drop_constraint("uq_products_sku_code", "products", type_="unique")
    for col in (
        "updated_at",
        "deleted_at",
        "low_stock_threshold",
        "order_multiple",
        "min_order_qty",
        "is_returnable",
        "is_cold_chain",
        "schedule_classification",
        "igst_rate",
        "default_trade_rate",
        "unit_of_measure",
        "dosage_form",
        "tax_configuration_id",
        "category_id",
        "manufacturer_id",
        "sku_code",
    ):
        op.drop_column("products", col)

    op.drop_column("delivery_profiles", "updated_at")
    op.drop_column("delivery_profiles", "created_at")
    op.drop_column("delivery_profiles", "driver_license_no")

    op.drop_constraint(
        "ck_shopkeeper_credit_limit_nonneg", "shopkeeper_profiles", type_="check"
    )
    op.drop_index("ix_shopkeeper_profiles_gstin", table_name="shopkeeper_profiles")
    op.drop_constraint(
        "fk_shopkeeper_profiles_verified_by", "shopkeeper_profiles", type_="foreignkey"
    )
    for col in (
        "updated_at",
        "created_at",
        "deleted_at",
        "rejection_reason",
        "verified_at",
        "verified_by",
        "is_serviceable",
        "credit_override_allowed",
        "customer_tier",
        "pincode",
        "state_code",
        "state",
        "fssai_no",
        "drug_license_expiry",
    ):
        op.drop_column("shopkeeper_profiles", col)

    op.drop_constraint("ck_users_failed_logins_nonneg", "users", type_="check")
    op.drop_constraint("ck_users_email_or_phone", "users", type_="check")
    for col in (
        "deleted_at",
        "mfa_secret_encrypted",
        "mfa_enabled",
        "password_changed_at",
        "last_login_at",
        "locked_until",
        "failed_login_attempts",
    ):
        op.drop_column("users", col)

    # --- Reverse Group D ---
    op.drop_index("ix_goods_receipt_lines_product_id", table_name="goods_receipt_lines")
    op.drop_index("ix_goods_receipt_lines_goods_receipt_id", table_name="goods_receipt_lines")
    op.drop_table("goods_receipt_lines")

    op.drop_index("ix_goods_receipts_warehouse_id", table_name="goods_receipts")
    op.drop_index("ix_goods_receipts_supplier_id", table_name="goods_receipts")
    op.drop_index("ix_goods_receipts_status", table_name="goods_receipts")
    op.drop_index("ix_goods_receipts_purchase_order_id", table_name="goods_receipts")
    op.drop_index("ix_goods_receipts_purchase_invoice_id", table_name="goods_receipts")
    op.drop_table("goods_receipts")

    op.drop_index("ix_purchase_invoices_supplier_id", table_name="purchase_invoices")
    op.drop_index("ix_purchase_invoices_purchase_order_id", table_name="purchase_invoices")
    op.drop_table("purchase_invoices")

    op.drop_index("ix_purchase_order_items_purchase_order_id", table_name="purchase_order_items")
    op.drop_index("ix_purchase_order_items_product_id", table_name="purchase_order_items")
    op.drop_table("purchase_order_items")

    op.drop_index("ix_purchase_orders_warehouse_id", table_name="purchase_orders")
    op.drop_index("ix_purchase_orders_supplier_id", table_name="purchase_orders")
    op.drop_index("ix_purchase_orders_status", table_name="purchase_orders")
    op.drop_table("purchase_orders")

    op.drop_index("ix_schemes_shopkeeper_id", table_name="schemes")
    op.drop_index("ix_schemes_product_id", table_name="schemes")
    op.drop_table("schemes")

    op.drop_index("ix_price_lists_shopkeeper_id", table_name="price_lists")
    op.drop_index("ix_price_lists_product_id", table_name="price_lists")
    op.drop_index("ix_price_lists_customer_tier", table_name="price_lists")
    op.drop_table("price_lists")

    op.drop_index("ix_supplier_offers_supplier_id", table_name="supplier_offers")
    op.drop_index("ix_supplier_offers_review_status", table_name="supplier_offers")
    op.drop_index("ix_supplier_offers_product_id", table_name="supplier_offers")
    op.drop_table("supplier_offers")

    # --- Reverse Group C ---
    op.drop_index("ix_notification_outbox_status_retry", table_name="notification_outbox")
    op.drop_table("notification_outbox")

    op.drop_index("ix_notifications_recipient_user_id", table_name="notifications")
    op.drop_index("ix_notifications_recipient_supplier_user_id", table_name="notifications")
    op.drop_table("notifications")

    op.drop_index("ix_document_metadata_owner", table_name="document_metadata")
    op.drop_table("document_metadata")

    op.drop_index("ix_password_reset_tokens_user_id", table_name="password_reset_tokens")
    op.drop_index(
        "ix_password_reset_tokens_supplier_user_id", table_name="password_reset_tokens"
    )
    op.drop_table("password_reset_tokens")

    op.drop_index("ix_refresh_tokens_user_id", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_token_family_id", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_supplier_user_id", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_session_id", table_name="refresh_tokens")
    op.drop_index("ix_refresh_tokens_revoked_at", table_name="refresh_tokens")
    op.drop_table("refresh_tokens")

    op.drop_index("ix_user_sessions_user_id", table_name="user_sessions")
    op.drop_index("ix_user_sessions_supplier_user_id", table_name="user_sessions")
    op.drop_index("ix_user_sessions_revoked_at", table_name="user_sessions")
    op.drop_index("ix_user_sessions_access_jti", table_name="user_sessions")
    op.drop_table("user_sessions")

    # --- Reverse Group B ---
    op.drop_index("ix_supplier_users_supplier_id", table_name="supplier_users")
    op.drop_index("ix_supplier_users_phone", table_name="supplier_users")
    op.drop_index("ix_supplier_users_email", table_name="supplier_users")
    op.drop_table("supplier_users")

    op.drop_index("ix_storage_locations_warehouse_id", table_name="storage_locations")
    op.drop_table("storage_locations")

    # --- Reverse Group A ---
    op.drop_table("idempotency_keys")

    op.drop_index("ix_audit_events_occurred_at", table_name="audit_events")
    op.drop_index("ix_audit_events_entity", table_name="audit_events")
    op.drop_index("ix_audit_events_actor", table_name="audit_events")
    op.drop_index("ix_audit_events_action", table_name="audit_events")
    op.drop_table("audit_events")

    op.drop_index("ix_tax_configurations_hsn_code", table_name="tax_configurations")
    op.drop_table("tax_configurations")

    op.drop_table("system_config")

    op.drop_index("ix_suppliers_verification_status", table_name="suppliers")
    op.drop_index("ix_suppliers_gstin", table_name="suppliers")
    op.drop_index("ix_suppliers_business_name", table_name="suppliers")
    op.drop_table("suppliers")

    op.drop_index("ix_categories_name", table_name="categories")
    op.drop_table("categories")

    op.drop_index("ix_manufacturers_name", table_name="manufacturers")
    op.drop_table("manufacturers")

    op.drop_table("warehouses")

    bind = op.get_bind()
    for enum_type in reversed(NEW_ENUMS):
        enum_type.drop(bind, checkfirst=True)
