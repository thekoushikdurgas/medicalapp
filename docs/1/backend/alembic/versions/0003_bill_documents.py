"""add bill_documents for supplier bill import

Revision ID: 0003_bill_documents
Revises: 0002_complete_v1_schema
Create Date: 2026-12-16
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import context, op
from sqlalchemy.dialects import postgresql

revision: str = "0003_bill_documents"
down_revision: Union[str, None] = "0002_complete_v1_schema"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    bind = op.get_bind()
    if not context.is_offline_mode():
        inspector = sa.inspect(bind)
        if "bill_documents" in inspector.get_table_names():
            return

    bill_doc_class = postgresql.ENUM(
        "PURCHASE",
        "SALE",
        "CLOSING_STOCK",
        "UNKNOWN",
        name="bill_doc_class",
        create_type=False,
    )
    bill_parse_status = postgresql.ENUM(
        "UPLOADED",
        "PARSED",
        "NEEDS_REVIEW",
        "COMMITTED",
        "FAILED",
        name="bill_parse_status",
        create_type=False,
    )
    bill_doc_class.create(bind, checkfirst=True)
    bill_parse_status.create(bind, checkfirst=True)

    op.create_table(
        "bill_documents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=100), nullable=False),
        sa.Column("storage_path", sa.String(length=500), nullable=False),
        sa.Column("doc_class", bill_doc_class, nullable=False),
        sa.Column("parse_status", bill_parse_status, nullable=False),
        sa.Column("parsed_json", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("committed_ref_type", sa.String(length=50), nullable=True),
        sa.Column("committed_ref_id", sa.Uuid(), nullable=True),
        sa.Column("uploaded_by", sa.Uuid(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["uploaded_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "idx_bill_documents_status",
        "bill_documents",
        ["parse_status", "created_at"],
    )


def downgrade() -> None:
    bind = op.get_bind()
    table_exists = True
    if not context.is_offline_mode():
        inspector = sa.inspect(bind)
        table_exists = "bill_documents" in inspector.get_table_names()
    if table_exists:
        op.drop_index("idx_bill_documents_status", table_name="bill_documents")
        op.drop_table("bill_documents")
    op.execute("DROP TYPE IF EXISTS bill_parse_status")
    op.execute("DROP TYPE IF EXISTS bill_doc_class")
