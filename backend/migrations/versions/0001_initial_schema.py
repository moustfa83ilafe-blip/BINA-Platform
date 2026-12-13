"""Create the initial BINA relational schema.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
from app.database import Base
from app import models  # noqa: F401

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None

UPDATED_TABLES = (
    "organizations",
    "users",
    "buildings",
    "assets",
    "work_orders",
    "inventory_items",
)


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS pgcrypto")
    op.execute("CREATE SCHEMA IF NOT EXISTS bina")
    # Keep the original baseline immutable: new tables are introduced by later revisions.
    initial_tables = [\n        table for table in Base.metadata.sorted_tables\n        if table.name not in {"attachments", "notification_email_outbox"}\n    ]
    Base.metadata.create_all(bind=op.get_bind(), tables=initial_tables, checkfirst=True)
    op.execute("""
        CREATE OR REPLACE FUNCTION bina.update_modified_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql
    """)
    for table in UPDATED_TABLES:
        op.execute(f"DROP TRIGGER IF EXISTS trg_{table}_updated_at ON bina.{table}")
        op.execute(
            f"CREATE TRIGGER trg_{table}_updated_at "
            f"BEFORE UPDATE ON bina.{table} "
            "FOR EACH ROW EXECUTE FUNCTION bina.update_modified_column()"
        )


def downgrade() -> None:
    for table in UPDATED_TABLES:
        op.execute(f"DROP TRIGGER IF EXISTS trg_{table}_updated_at ON bina.{table}")
    Base.metadata.drop_all(bind=op.get_bind(), checkfirst=True)
    op.execute("DROP FUNCTION IF EXISTS bina.update_modified_column()")
