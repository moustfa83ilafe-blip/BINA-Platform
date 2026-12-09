"""Separate manual material costs from inventory-issued materials.

Revision ID: 0003_material_cost_split
Revises: 0002_attachments
"""
from alembic import op
import sqlalchemy as sa

revision = "0003_material_cost_split"
down_revision = "0002_attachments"
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)
    columns = {column["name"] for column in inspector.get_columns("work_orders", schema="bina")}

    # The initial baseline builds tables from current ORM metadata, so on a
    # fresh database this column may already exist before this revision runs.
    if "additional_material_cost" not in columns:
        op.add_column(
            "work_orders",
            sa.Column(
                "additional_material_cost",
                sa.Numeric(14, 2),
                nullable=False,
                server_default=sa.text("0"),
            ),
            schema="bina",
        )

    # Preserve existing totals: the part not explained by itemized inventory
    # rows is carried forward as a separately reviewable manual amount.
    op.execute("""
        UPDATE bina.work_orders AS wo
        SET additional_material_cost = GREATEST(
            wo.material_cost - COALESCE((
                SELECT SUM(wom.quantity_used * wom.unit_cost)
                FROM bina.work_order_materials AS wom
                WHERE wom.work_order_id = wo.id
                  AND wom.organization_id = wo.organization_id
            ), 0),
            0
        )
    """)
    op.execute("""
        UPDATE bina.work_orders AS wo
        SET material_cost = wo.additional_material_cost + COALESCE((
            SELECT SUM(wom.quantity_used * wom.unit_cost)
            FROM bina.work_order_materials AS wom
            WHERE wom.work_order_id = wo.id
              AND wom.organization_id = wo.organization_id
        ), 0)
    """)

    constraints = {
        constraint["name"]
        for constraint in inspector.get_check_constraints("work_orders", schema="bina")
    }
    if "chk_work_orders_additional_material_cost" not in constraints:
        op.create_check_constraint(
            "chk_work_orders_additional_material_cost",
            "work_orders",
            "additional_material_cost >= 0",
            schema="bina",
        )


def downgrade() -> None:
    op.drop_column("work_orders", "additional_material_cost", schema="bina")
