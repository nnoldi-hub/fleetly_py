"""add incidents table

Revision ID: 0008_incidents
Revises: 0007_maintenance
Create Date: 2026-06-09
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0008_incidents"
down_revision: str | None = "0007_maintenance"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    incidenttype_enum = postgresql.ENUM(
        "accident", "theft", "vandalism", "breakdown", "traffic_fine", "other",
        name="incidenttype",
    )
    incidenttype_enum.create(op.get_bind(), checkfirst=True)

    incidentstatus_enum = postgresql.ENUM(
        "open", "investigating", "resolved",
        name="incidentstatus",
    )
    incidentstatus_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "incidents",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("company_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("vehicle_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("driver_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column(
            "incident_type",
            sa.Enum("accident", "theft", "vandalism", "breakdown", "traffic_fine", "other",
                    name="incidenttype"),
            nullable=False,
        ),
        sa.Column(
            "status",
            sa.Enum("open", "investigating", "resolved", name="incidentstatus"),
            nullable=False,
            server_default="open",
        ),
        sa.Column("incident_date", sa.Date, nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("location", sa.String(255), nullable=True),
        sa.Column("estimated_cost", sa.Numeric(10, 2), nullable=True),
        sa.Column("final_cost", sa.Numeric(10, 2), nullable=True),
        sa.Column("resolution_notes", sa.Text, nullable=True),
        sa.Column("file_path", sa.String(500), nullable=True),
        sa.Column("file_name", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["company_id"], ["companies.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vehicle_id"], ["vehicles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["driver_id"], ["drivers.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_incidents_company_id", "incidents", ["company_id"])
    op.create_index("ix_incidents_vehicle_id", "incidents", ["vehicle_id"])
    op.create_index("ix_incidents_driver_id", "incidents", ["driver_id"])
    op.create_index("ix_incidents_status", "incidents", ["status"])


def downgrade() -> None:
    op.drop_index("ix_incidents_status", table_name="incidents")
    op.drop_index("ix_incidents_driver_id", table_name="incidents")
    op.drop_index("ix_incidents_vehicle_id", table_name="incidents")
    op.drop_index("ix_incidents_company_id", table_name="incidents")
    op.drop_table("incidents")
    op.execute("DROP TYPE IF EXISTS incidentstatus")
    op.execute("DROP TYPE IF EXISTS incidenttype")
