"""add documents and notifications tables

Revision ID: 0005_documents_notifications
Revises: 0004_drivers
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0005_documents_notifications"
down_revision: str | None = "0004_drivers"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    documenttype_enum = postgresql.ENUM(
        "itp", "rca", "casco", "vignette", "registration", "driver_license", "medical", "other",
        name="documenttype",
    )
    documenttype_enum.create(op.get_bind(), checkfirst=True)

    documententitytype_enum = postgresql.ENUM(
        "vehicle", "driver", name="documententitytype"
    )
    documententitytype_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "doc_type",
            sa.Enum("itp", "rca", "casco", "vignette", "registration",
                    "driver_license", "medical", "other", name="documenttype"),
            nullable=False,
        ),
        sa.Column(
            "entity_type",
            sa.Enum("vehicle", "driver", name="documententitytype"),
            nullable=False,
        ),
        sa.Column("vehicle_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("driver_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("expiry_date", sa.Date, nullable=True),
        sa.Column("file_path", sa.String(500), nullable=True),
        sa.Column("file_name", sa.String(255), nullable=True),
        sa.Column("file_size", sa.Integer, nullable=True),
        sa.Column("notes", sa.String(1000), nullable=True),
        sa.Column("deleted_at", sa.Date, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vehicle_id"], ["vehicles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["driver_id"], ["drivers.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_documents_company_id", "documents", ["company_id"])
    op.create_index("ix_documents_vehicle_id", "documents", ["vehicle_id"])
    op.create_index("ix_documents_driver_id", "documents", ["driver_id"])

    notificationtype_enum = postgresql.ENUM(
        "document_expiry", "license_expiry", name="notificationtype"
    )
    notificationtype_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "notifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "notif_type",
            sa.Enum("document_expiry", "license_expiry", name="notificationtype"),
            nullable=False,
        ),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("message", sa.Text, nullable=False),
        sa.Column("is_read", sa.Boolean, nullable=False, server_default=sa.text("false")),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("driver_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["document_id"], ["documents.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["driver_id"], ["drivers.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_notifications_company_id", "notifications", ["company_id"])


def downgrade() -> None:
    op.drop_index("ix_notifications_company_id", table_name="notifications")
    op.drop_table("notifications")
    op.execute("DROP TYPE IF EXISTS notificationtype")
    op.drop_index("ix_documents_driver_id", table_name="documents")
    op.drop_index("ix_documents_vehicle_id", table_name="documents")
    op.drop_index("ix_documents_company_id", table_name="documents")
    op.drop_table("documents")
    op.execute("DROP TYPE IF EXISTS documententitytype")
    op.execute("DROP TYPE IF EXISTS documenttype")
