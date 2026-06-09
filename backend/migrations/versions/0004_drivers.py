"""add drivers table

Revision ID: 0004_drivers
Revises: 0003_vehicles
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004_drivers"
down_revision: str | None = "0003_vehicles"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    licensecategory_enum = postgresql.ENUM(
        "A", "A1", "A2", "B", "BE", "C", "CE", "D", "DE", name="licensecategory"
    )
    licensecategory_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "drivers",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=True),
        sa.Column("phone", sa.String(30), nullable=True),
        sa.Column("cnp_encrypted", sa.LargeBinary, nullable=True),
        sa.Column("license_number", sa.String(50), nullable=True),
        sa.Column(
            "license_category",
            sa.Enum("A", "A1", "A2", "B", "BE", "C", "CE", "D", "DE", name="licensecategory"),
            nullable=True,
        ),
        sa.Column("license_expiry", sa.Date, nullable=True),
        sa.Column("assigned_vehicle_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("deleted_at", sa.Date, nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["assigned_vehicle_id"], ["vehicles.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_drivers_company_id", "drivers", ["company_id"])


def downgrade() -> None:
    op.drop_index("ix_drivers_company_id", table_name="drivers")
    op.drop_table("drivers")
    op.execute("DROP TYPE IF EXISTS licensecategory")
