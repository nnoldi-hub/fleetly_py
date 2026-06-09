"""add fuel_entries table

Revision ID: 0006_fuel_entries
Revises: 0005_documents_notifications
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0006_fuel_entries"
down_revision: str | None = "0005_documents_notifications"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "fuel_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vehicle_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("entry_date", sa.Date, nullable=False),
        sa.Column("liters", sa.Numeric(8, 2), nullable=False),
        sa.Column("cost_per_liter", sa.Numeric(8, 3), nullable=False),
        sa.Column("total_cost", sa.Numeric(10, 2), nullable=False),
        sa.Column("km_at_entry", sa.Integer, nullable=False),
        sa.Column("fuel_type", sa.String(20), nullable=False, server_default="diesel"),
        sa.Column("station", sa.String(100), nullable=True),
        sa.Column("notes", sa.String(500), nullable=True),
        sa.Column("consumption_per_100km", sa.Numeric(6, 2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vehicle_id"], ["vehicles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_fuel_entries_vehicle_id", "fuel_entries", ["vehicle_id"])
    op.create_index("ix_fuel_entries_company_id", "fuel_entries", ["company_id"])
    op.create_index("ix_fuel_entries_entry_date", "fuel_entries", ["entry_date"])


def downgrade() -> None:
    op.drop_index("ix_fuel_entries_entry_date", table_name="fuel_entries")
    op.drop_index("ix_fuel_entries_company_id", table_name="fuel_entries")
    op.drop_index("ix_fuel_entries_vehicle_id", table_name="fuel_entries")
    op.drop_table("fuel_entries")
