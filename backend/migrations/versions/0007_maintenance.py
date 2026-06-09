"""add maintenance_records table

Revision ID: 0007_maintenance
Revises: 0006_fuel_entries
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0007_maintenance"
down_revision: str | None = "0006_fuel_entries"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    maintenancetype_enum = postgresql.ENUM(
        "oil_change", "tires", "brakes", "timing_belt",
        "filters", "battery", "inspection", "other",
        name="maintenancetype",
    )
    maintenancetype_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "maintenance_records",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vehicle_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column(
            "maintenance_type",
            sa.Enum(
                "oil_change", "tires", "brakes", "timing_belt",
                "filters", "battery", "inspection", "other",
                name="maintenancetype",
            ),
            nullable=False,
        ),
        sa.Column("description", sa.String(500), nullable=True),
        sa.Column("performed_date", sa.Date, nullable=False),
        sa.Column("km_at_maintenance", sa.Integer, nullable=False),
        sa.Column("next_date", sa.Date, nullable=True),
        sa.Column("next_km", sa.Integer, nullable=True),
        sa.Column("cost", sa.Numeric(10, 2), nullable=True),
        sa.Column("service_name", sa.String(200), nullable=True),
        sa.Column("notes", sa.String(1000), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vehicle_id"], ["vehicles.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_maintenance_vehicle_id", "maintenance_records", ["vehicle_id"])
    op.create_index("ix_maintenance_company_id", "maintenance_records", ["company_id"])


def downgrade() -> None:
    op.drop_index("ix_maintenance_company_id", table_name="maintenance_records")
    op.drop_index("ix_maintenance_vehicle_id", table_name="maintenance_records")
    op.drop_table("maintenance_records")
    op.execute("DROP TYPE IF EXISTS maintenancetype")
