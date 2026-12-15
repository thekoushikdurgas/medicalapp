"""Initial identity, catalogue, stock and order schema."""

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

user_role_enum = postgresql.ENUM(
    "SUPER_ADMIN",
    "ADMIN",
    "WAREHOUSE",
    "DELIVERY",
    "SHOPKEEPER",
    name="user_role",
    create_type=False,
)
shopkeeper_status_enum = postgresql.ENUM(
    "PENDING",
    "APPROVED",
    "REJECTED",
    name="shopkeeper_status",
    create_type=False,
)
order_status_enum = postgresql.ENUM(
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


def upgrade():
    bind = op.get_bind()
    user_role_enum.create(bind, checkfirst=True)
    shopkeeper_status_enum.create(bind, checkfirst=True)
    order_status_enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=20), nullable=True),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("role", user_role_enum, nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_phone", "users", ["phone"], unique=True)
    op.create_index("ix_users_role", "users", ["role"], unique=False)

    op.create_table(
        "products",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("composition", sa.Text(), nullable=True),
        sa.Column("manufacturer", sa.String(length=255), nullable=True),
        sa.Column("pack_size", sa.String(length=50), nullable=False),
        sa.Column("hsn_code", sa.String(length=20), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("default_mrp", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("sgst_rate", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("cgst_rate", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("display_priority", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_products_category", "products", ["category"], unique=False)
    op.create_index("ix_products_hsn_code", "products", ["hsn_code"], unique=False)
    op.create_index("ix_products_manufacturer", "products", ["manufacturer"], unique=False)
    op.create_index("ix_products_name", "products", ["name"], unique=False)

    op.create_table(
        "shopkeeper_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("shop_name", sa.String(length=255), nullable=False),
        sa.Column("shop_address", sa.Text(), nullable=False),
        sa.Column("gstin", sa.String(length=15), nullable=True),
        sa.Column("drug_license_no", sa.String(length=50), nullable=True),
        sa.Column("area", sa.String(length=100), nullable=True),
        sa.Column("city", sa.String(length=100), nullable=False),
        sa.Column("credit_limit", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("outstanding_balance", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("verification_status", shopkeeper_status_enum, nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(
        "ix_shopkeeper_profiles_area", "shopkeeper_profiles", ["area"], unique=False
    )

    op.create_table(
        "delivery_profiles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vehicle_type", sa.String(length=50), nullable=False),
        sa.Column("vehicle_number", sa.String(length=20), nullable=True),
        sa.Column("assigned_area", sa.String(length=100), nullable=True),
        sa.Column("is_available", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    op.create_table(
        "stock_batches",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("batch_number", sa.String(length=50), nullable=False),
        sa.Column("expiry_date", sa.Date(), nullable=False),
        sa.Column("purchase_rate", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("mrp", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("quantity_received", sa.Integer(), nullable=False),
        sa.Column("quantity_available", sa.Integer(), nullable=False),
        sa.Column("quantity_sold", sa.Integer(), nullable=False),
        sa.Column("is_quarantined", sa.Boolean(), nullable=False),
        sa.Column("supplier_invoice_no", sa.String(length=50), nullable=True),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("quantity_available >= 0", name="ck_stock_available_nonnegative"),
        sa.CheckConstraint("quantity_received >= 0", name="ck_stock_received_nonnegative"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("product_id", "batch_number", name="uq_product_batch"),
    )
    op.create_index(
        "ix_stock_batch_fefo",
        "stock_batches",
        ["product_id", "expiry_date", "quantity_available"],
        unique=False,
    )
    op.create_index(
        "ix_stock_batches_expiry_date", "stock_batches", ["expiry_date"], unique=False
    )
    op.create_index("ix_stock_batches_product_id", "stock_batches", ["product_id"], unique=False)

    op.create_table(
        "orders",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_number", sa.String(length=30), nullable=False),
        sa.Column("shopkeeper_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("confirmed_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("status", order_status_enum, nullable=False),
        sa.Column("remarks", sa.Text(), nullable=True),
        sa.Column("total_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("discount_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("gst_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("net_amount", sa.Numeric(precision=12, scale=2), nullable=False),
        sa.Column("placed_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["confirmed_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["shopkeeper_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("order_number"),
    )
    op.create_index("ix_orders_shopkeeper_id", "orders", ["shopkeeper_id"], unique=False)
    op.create_index("ix_orders_status", "orders", ["status"], unique=False)

    op.create_table(
        "order_items",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("product_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("unit_rate", sa.Numeric(precision=10, scale=2), nullable=False),
        sa.Column("discount_pct", sa.Numeric(precision=5, scale=2), nullable=False),
        sa.ForeignKeyConstraint(["order_id"], ["orders.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["product_id"], ["products.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_order_items_order_id", "order_items", ["order_id"], unique=False)

    op.create_table(
        "stock_movements",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stock_batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("movement_type", sa.String(length=30), nullable=False),
        sa.Column("quantity_delta", sa.Integer(), nullable=False),
        sa.Column("reference_type", sa.String(length=40), nullable=True),
        sa.Column("reference_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.ForeignKeyConstraint(["stock_batch_id"], ["stock_batches.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_stock_movements_stock_batch_id",
        "stock_movements",
        ["stock_batch_id"],
        unique=False,
    )

    op.create_table(
        "order_allocations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("order_item_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("stock_batch_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("quantity", sa.Integer(), nullable=False),
        sa.Column("allocated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["order_item_id"], ["order_items.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["stock_batch_id"], ["stock_batches.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_order_allocations_order_item_id",
        "order_allocations",
        ["order_item_id"],
        unique=False,
    )
    op.create_index(
        "ix_order_allocations_stock_batch_id",
        "order_allocations",
        ["stock_batch_id"],
        unique=False,
    )


def downgrade():
    op.drop_index("ix_order_allocations_stock_batch_id", table_name="order_allocations")
    op.drop_index("ix_order_allocations_order_item_id", table_name="order_allocations")
    op.drop_table("order_allocations")

    op.drop_index("ix_stock_movements_stock_batch_id", table_name="stock_movements")
    op.drop_table("stock_movements")

    op.drop_index("ix_order_items_order_id", table_name="order_items")
    op.drop_table("order_items")

    op.drop_index("ix_orders_status", table_name="orders")
    op.drop_index("ix_orders_shopkeeper_id", table_name="orders")
    op.drop_table("orders")

    op.drop_index("ix_stock_batches_product_id", table_name="stock_batches")
    op.drop_index("ix_stock_batches_expiry_date", table_name="stock_batches")
    op.drop_index("ix_stock_batch_fefo", table_name="stock_batches")
    op.drop_table("stock_batches")

    op.drop_table("delivery_profiles")

    op.drop_index("ix_shopkeeper_profiles_area", table_name="shopkeeper_profiles")
    op.drop_table("shopkeeper_profiles")

    op.drop_index("ix_products_name", table_name="products")
    op.drop_index("ix_products_manufacturer", table_name="products")
    op.drop_index("ix_products_hsn_code", table_name="products")
    op.drop_index("ix_products_category", table_name="products")
    op.drop_table("products")

    op.drop_index("ix_users_role", table_name="users")
    op.drop_index("ix_users_phone", table_name="users")
    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    bind = op.get_bind()
    order_status_enum.drop(bind, checkfirst=True)
    shopkeeper_status_enum.drop(bind, checkfirst=True)
    user_role_enum.drop(bind, checkfirst=True)
