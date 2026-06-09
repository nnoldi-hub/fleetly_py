"""add vehicles table

Revision ID: 0003_vehicles
Revises: 0002_company_user
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003_vehicles"
down_revision: str | None = "0002_company_user"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    fueltype_enum = postgresql.ENUM(
        "gasoline", "diesel", "electric", "hybrid", "lpg", name="fueltype"
    )
    fueltype_enum.create(op.get_bind(), checkfirst=True)

    vehiclestatus_enum = postgresql.ENUM(
        "active", "in_repair", "retired", name="vehiclestatus"
    )
    vehiclestatus_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "vehicles",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("plate_number", sa.String(20), nullable=False),
        sa.Column("vin", sa.String(17), nullable=True),
        sa.Column("make", sa.String(100), nullable=False),
        sa.Column("model", sa.String(100), nullable=False),
        sa.Column("year", sa.Integer, nullable=False),
        sa.Column("color", sa.String(50), nullable=True),
        sa.Column(
            "fuel_type",
            sa.Enum("gasoline", "diesel", "electric", "hybrid", "lpg", name="fueltype"),
            nullable=False,
            server_default="diesel",
        ),
        sa.Column(
            "status",
            sa.Enum("active", "in_repair", "retired", name="vehiclestatus"),
            nullable=False,
            server_default="active",
        ),
        sa.Column("current_km", sa.Integer, nullable=False, server_default="0"),
        sa.Column("purchase_date", sa.Date, nullable=True),
        sa.Column("purchase_price", sa.Numeric(12, 2), nullable=True),
        sa.Column("deleted_at", sa.Date, nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_vehicles_company_id", "vehicles", ["company_id"])
    op.create_unique_constraint("uq_vehicle_plate_company", "vehicles", ["plate_number", "company_id"])


def downgrade() -> None:
    op.drop_constraint("uq_vehicle_plate_company", "vehicles", type_="unique")
    op.drop_index("ix_vehicles_company_id", table_name="vehicles")
    op.drop_table("vehicles")
    op.execute("DROP TYPE IF EXISTS vehiclestatus")
    op.execute("DROP TYPE IF EXISTS fueltype")
